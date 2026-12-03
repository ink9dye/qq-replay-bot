"""Compile the two recorded selections of the same fusion monster into its bound use on the current script."""
from contextlib import contextmanager
from pathlib import Path
import tempfile

from bot import replay_compat as C
import replay_pc_choices as choices

CARD = 'c22011594.lua'
HISTORICAL = '5146e5e2d36f91036d49a3ac1faa5d79475a494758037f826bae9409e0549076'
CURRENT = 'f29438648b308070f87d532535a2e01989b1fde0de1dba3d274cbfc17df36e29'
PROCEDURE = 'a49044aca6ee41d26571957e33dcda628a9a51702334ac7588a933efeabe2a3c'
QUESTION = 22011594 * 16 + 1


def applicable(scripts, target):
    return (scripts.get(CARD) == HISTORICAL and scripts.get('procedure.lua') == PROCEDURE
            and target['scripts'].get(CARD) == CURRENT)


def extra(field, player):
    return next(cards for side, zone, _, cards in field if side == player and zone == 64)


def confirmations(reference, target, mapping):
    if not applicable(reference.get('dependencies', {}).get('scripts', {}), target):
        return []
    trace = reference['trace']
    pairs = []
    for first in range(len(trace) - 4):
        show, grave, yes, confirm, material = trace[first:first+5]
        if [s['type'] for s in (show, grave, yes, confirm, material)] != [15, 15, 13, 15, 26]:
            continue
        body = bytes.fromhex(show['body'])
        if (len(body) != 13 or body[0] not in (0, 1) or body[1:5] != bytes((0, 1, 1, 1))
                or body[9:11] != bytes((body[0], 64)) or body != bytes.fromhex(confirm['body'])
                or show['response'] != '0100' or confirm['response'] != '0100'):
            continue
        player = body[0]
        choice = bytes.fromhex(grave['body'])
        if (len(choice) != 13 or choice[:5] != body[:5] or choice[9:11] != bytes((player, 16))
                or grave['response'] != '0100' or yes['response'] != '01000000'
                or bytes.fromhex(yes['body']) != bytes([player]) + QUESTION.to_bytes(4, 'little')
                or bytes.fromhex(material['body'])[0] != player or show['field'] != confirm['field']):
            continue
        code = int.from_bytes(body[5:9], 'little')
        target_code = mapping.get(code, code)
        if extra(show['field'], player).count(target_code) != 1:
            continue
        pairs.append(dict(source_show=first, source_confirmation=first+3, target_show=first-len(pairs),
                          player=player, source_card=code, card=target_code, source_slot=body[11],
                          source_inputs=[dict(index=first+k, type=r['type'], body=r['body'], response=r['response'])
                                         for k,r in enumerate((show,grave,yes,confirm))]))
    return pairs


@contextmanager
def observe():
    """Read raw native messages and count actual responses for each separate engine invocation."""
    base = C.N.Core
    runs = []
    types = {C.N.MSG_CONFIRM_CARDS, C.N.MSG_MOVE, C.N.MSG_SPSUMMONING, C.N.MSG_SPSUMMONED,
             C.N.MSG_CHAIN_SOLVED, C.N.MSG_CHAIN_END}
    class Reader(base):
        def __init__(self, *args):
            super().__init__(*args)
            self.inputs = 0
            self.observed = []
            runs.append(self.observed)

        def messages(self, duel):
            messages, flag = super().messages(duel)
            self.observed.extend((self.inputs, m.type, m.body) for m in messages if m.type in types)
            return messages, flag

        def respond(self, duel, payload):
            super().respond(duel, payload)
            self.inputs += 1
    try:
        C.N.Core = Reader
        yield runs
    finally:
        C.N.Core = base


def confirm_use(pair, trace, events):
    start, player, code = pair['target_show'], pair['player'], pair['card']
    show, grave, yes, material = trace[start:start+4]
    body = bytes.fromhex(show['body'])
    C.require([s['type'] for s in (show,grave,yes,material)] == [15,15,13,26]
              and len(body) == 13 and body[:5] == bytes((player,0,1,1,1))
              and body[9:11] == bytes((player,64)) and int.from_bytes(body[5:9],'little') == code
              and show['response'] == '0100' and yes['response'] == '01000000'
              and bytes.fromhex(yes['body']) == bytes([player])+QUESTION.to_bytes(4,'little')
              and extra(show['field'],player).count(code) == 1, 'current_bound_fusion_prompt_changed')
    slot = body[11]
    revealed = []
    moved = []
    summoned = []
    ended = []
    for sent, kind, raw in events:
        if sent <= start:continue
        if kind in (C.N.MSG_CHAIN_SOLVED,C.N.MSG_CHAIN_END):break
        if kind == C.N.MSG_CONFIRM_CARDS and sent == start+1:
            if (len(raw)==10 and raw[0]==1-player and raw[2]==1 and raw[3:]==body[5:12]):
                revealed.append(raw.hex())
        if sent < start+3:continue
        if kind==C.N.MSG_MOVE and raw[:4]==body[5:9] and raw[4:7]==bytes((player,64,slot)) and raw[8:10]==bytes((player,4)):
            moved.append(raw)
        if kind==C.N.MSG_SPSUMMONING and raw[:4]==body[5:9] and raw[4:6]==bytes((player,4)):
            summoned.append(raw)
        if kind==C.N.MSG_SPSUMMONED and summoned:ended.append(sent)
    C.require(len(revealed)==len(moved)==len(summoned)==len(ended)==1
              and moved[0][8:12]==summoned[0][4:8], 'current_bound_fusion_use_unproven')
    return dict(revealed=revealed[0], move=moved[0].hex(), summon=summoned[0].hex(),
                summon_completed_after=ended[0], target_slot=slot)


def transform(source, dest, mapping, target, reference, pairs):
    original = C.N.parse_replay(source)
    trace = reference['trace']
    C.require(pairs and reference['playback'] in C.GOOD and
              reference['responses_consumed']==reference['responses_total']==len(trace) and
              [bytes.fromhex(s['response']) for s in trace]==list(original.responses), 'unbound_source_responses')
    projected = []
    bound = {p['source_confirmation']:p for p in pairs}
    for i, step in enumerate(trace):
        if i in bound:
            p = bound[i]
            C.require(projected[p['target_show']]['body']==step['body'] and
                      projected[p['target_show']]['response']==step['response'], 'second_fusion_choice_changed')
        else:
            projected.append(step)
    C.require(len(projected)+len(pairs)==len(trace), 'incomplete_fusion_accounting')
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        staging = Path(temp)/'projected.yrp'
        choices.patch_payload(source, staging, {}, [bytes.fromhex(s['response']) for s in projected])
        with observe() as runs:
            product, facts = choices.transform(staging,dest,mapping,target,dict(reference,trace=projected))
    facts.update(source_records=len(trace), target_records=len(projected), fusion_confirmations=pairs)
    if product:
        final, _ = product
        C.require(len(runs)==2 and final['dependencies']['scripts'].get(CARD)==CURRENT,
                  'independent_fusion_verifier_missing')
        for pair in pairs:
            pair['native_use']=confirm_use(pair,final['trace'],runs[-1])
    return product, facts
