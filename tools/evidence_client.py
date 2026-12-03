"""Fixed read-only research operations. Configure the origin and credentials in the host."""
from contextlib import closing, contextmanager
from dataclasses import dataclass, field
from itertools import permutations
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
from urllib.error import HTTPError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, ProxyHandler, Request

from bot.query_evidence import PROFILE_SECTIONS, validate_envelope, validate_envelope_11


def integer(low, high, default=None):
    result = dict(type='integer', minimum=low, maximum=high)
    if default is not None:
        result['default'] = default
    return result


def label(length):
    return dict(type='string', minLength=1, maxLength=length,
                pattern=r"^(?!.*(?:[/\\:;%?#\x00-\x1f\x7f]|--|['\x22]|\.\.|(?:[Ss][Ee][Ll][Ee][Cc][Tt]|[Dd][Rr][Oo][Pp]|[Ii][Nn][Ss][Ee][Rr][Tt]|[Dd][Ee][Ll][Ee][Tt][Ee]|[Uu][Pp][Dd][Aa][Tt][Ee]|[Uu][Nn][Ii][Oo][Nn])\s))\S(?:.*\S)?$")


CODE = integer(1, 4294967295)
DIGEST = dict(type='string', pattern='^[0-9a-f]{64}$')
LABEL = label(128)
STALE = dict(type='integer', enum=[0, 1], default=1)
SCOPE = dict(type='string', enum=['100', '200', 'all'], default='200')
THRESHOLD = dict(type='string', pattern=r'^(?:(?:0[0-9]{2}|[0-9]{1,2})(?:\.[0-9]{1,6})?|100(?:\.0{1,6})?)$', maxLength=10)
COMMON = dict(self_range=SCOPE, opponent_range=SCOPE, threshold=THRESHOLD, limit=integer(1, 500, 100))
MATRIX = dict(COMMON, row=LABEL, column=LABEL)
PREFIX = '/query-api/evidence/'


@dataclass(frozen=True)
class Operation:
    path: str
    kind: str
    view: str | None = None
    params: dict = field(default_factory=dict)
    required: tuple = ()

    def schema(self):
        return dict(type='object', additionalProperties=False, required=list(self.required),
                    properties=dict(allow_stale=STALE, **self.params))


SECTIONS = [','.join(items) for n in range(1, 5) for items in permutations(PROFILE_SECTIONS, n)]
OPS = {
    'get_card_winrate': Operation('/query-api/card/{code}/winrate', 'winrate',
        params=dict(code=CODE, limit=integer(1, 20, 20)), required=('code',)),
    'get_card_profile': Operation(PREFIX+'card/{code}/profile', 'card_profile',
        params=dict(code=CODE, sections=dict(type='string', enum=SECTIONS, default=','.join(PROFILE_SECTIONS)),
                    limit=integer(1, 20, 20)), required=('code',)),
    'get_meta_overview': Operation(PREFIX+'meta/overview', 'meta_overview'),
    'get_meta_matrix': Operation(PREFIX+'meta/matrix', 'matrix', 'table', MATRIX),
    'get_meta_matrix_cell': Operation(PREFIX+'meta/matrix-cell', 'matrix', 'cell', MATRIX, ('row','column')),
    'get_meta_card_report': Operation(PREFIX+'meta/card-report', 'card_report',
        params=dict(COMMON, min=integer(0, 1000000, 10), code=CODE, deck=LABEL)),
    'get_player_decks': Operation(PREFIX+'player/{name}/decks', 'player_build_side', 'decks',
        dict(name=label(100)), ('name',)),
    'get_player_side_plan': Operation(PREFIX+'player/{name}/side-plan', 'player_build_side', 'side_plan',
        dict(name=label(100), top=integer(1,12,6), recent=integer(1,10,5), min_side_games=integer(1,100,3),
             opponent_range=dict(type='integer',enum=[0,200],default=200), digest=DIGEST), ('name',)),
    'get_replay_locator': Operation(PREFIX+'replay/{digest}', 'replay_locator', params=dict(digest=DIGEST),
                                    required=('digest',))
}


def build_request(name, args):
    if not isinstance(name, str) or name not in OPS or type(args) is not dict:
        raise ValueError('unknown operation or invalid arguments')
    op = OPS[name]
    props = op.schema()['properties']
    if set(args) - props.keys() or set(op.required) - args.keys():
        raise ValueError('unexpected or missing parameter')
    path, query = op.path, {}
    for key, value in args.items():
        spec = props[key]
        if spec['type'] == 'integer':
            valid = type(value) is int and spec.get('minimum', value) <= value <= spec.get('maximum', value)
        else:
            valid = (type(value) is str and spec.get('minLength',0) <= len(value) <= spec.get('maxLength',4096)
                     and re.fullmatch(spec.get('pattern', r'.+'), value) is not None)
        if not valid or ('enum' in spec and value not in spec['enum']):
            raise ValueError('invalid parameter: ' + key)
        if '{'+key+'}' in path:
            path = path.replace('{'+key+'}', quote(str(value), safe=''))
        else:
            query[key] = value
    if name == 'get_card_winrate':
        query['precomputed_only'] = 1
    return path + ('?' + urlencode(sorted(query.items())) if query else '')


@dataclass(frozen=True)
class Reply:
    operation: str
    args: dict
    status: int
    raw: bytes = field(repr=False)

    @property
    def document(self):
        return json.loads(self.raw)


def decode(name, args, status, raw):
    doc = json.loads(raw)
    if type(doc) is not dict:
        raise ValueError('expected JSON object')
    if 'meta' in doc:
        version = doc['meta'].get('schema_version')
        legacy = name == 'get_card_winrate'
        valid = (version == '1.0' and validate_envelope(doc) if legacy else
                 version == '1.1' and validate_envelope_11(doc) and
                 (doc.get('kind'), doc.get('view')) == (OPS[name].kind, OPS[name].view))
        if not valid or status != (200 if doc['ok'] else 503):
            raise ValueError('unexpected evidence contract')
    elif not (status in (400,401,403,404,410,429,503) and doc.get('ok') is False
              and isinstance(doc.get('error'), str)):
        raise ValueError('expected structured error')
    return Reply(name, dict(args), status, raw)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


class EvidenceApiClient:
    def __init__(self, token=None, *, origin='http://127.0.0.1:8791'):
        parsed = urlsplit(origin)
        if origin != 'http://127.0.0.1:8791' and not (
                parsed.scheme == 'https' and parsed.hostname and parsed.port in (443,8443,None)
                and parsed.username is None and not (parsed.path or parsed.query or parsed.fragment)
                and re.fullmatch(r'https://[A-Za-z0-9.-]+(?::(?:443|8443))?', origin)):
            raise ValueError('trusted TLS origin or fixed loopback gateway required')
        self._origin = origin
        self._token = token if token is not None else os.environ['YGO_QUERY_ACCESS_TOKEN']
        self._opener = build_opener(ProxyHandler({}), NoRedirect())

    def dispatch_tool_call(self, tool_name, args):
        path = build_request(tool_name, args)
        request = Request(self._origin + path, headers={'Authorization':'Bearer '+self._token})
        try:
            response = self._opener.open(request, timeout=8)
        except HTTPError as error:
            response = error
        with response:
            raw = response.read((16 << 20) + 1)
            if len(raw) > 16 << 20:
                raise ValueError('oversize evidence')
            return decode(tool_name, args, response.status, raw)

    def get_card_winrate(self, code, **options):
        return self.dispatch_tool_call('get_card_winrate', dict(options, code=code))

    def get_card_profile(self, code, **options):
        return self.dispatch_tool_call('get_card_profile', dict(options, code=code))

    def get_meta_overview(self, **options):
        return self.dispatch_tool_call('get_meta_overview', options)

    def get_meta_matrix(self, **options):
        return self.dispatch_tool_call('get_meta_matrix', options)

    def get_meta_matrix_cell(self, row, column, **options):
        return self.dispatch_tool_call('get_meta_matrix_cell', dict(options, row=row, column=column))

    def get_meta_card_report(self, **options):
        return self.dispatch_tool_call('get_meta_card_report', options)

    def get_player_decks(self, name, **options):
        return self.dispatch_tool_call('get_player_decks', dict(options, name=name))

    def get_player_side_plan(self, name, **options):
        return self.dispatch_tool_call('get_player_side_plan', dict(options, name=name))

    def get_replay_locator(self, digest, **options):
        return self.dispatch_tool_call('get_replay_locator', dict(options, digest=digest))


def dispatch_tool_call(tool_name, args):
    build_request(tool_name, args)
    return EvidenceApiClient(origin=os.environ.get('YGO_QUERY_ORIGIN','http://127.0.0.1:8791')
                             ).dispatch_tool_call(tool_name, args).document


MATERIALS = {'matrix':'cache/matrix-200-200.json', 'card_report':'cache/card-report-200-200-min10.json',
             'card_dictionary':'cache/cards.json'}


class LocalSyncedEvidenceSource:
    """Read only committed, available WP4 statistics objects from one state transaction."""
    def __init__(self, root):
        self.root = Path(root).resolve()

    @contextmanager
    def snapshot(self):
        state = self.root/'.sync/state.sqlite3'
        if state.resolve() != state or not state.is_file():
            raise ValueError('missing verified WP4 state')
        with closing(sqlite3.connect(state.as_uri()+'?mode=ro', uri=True)) as db:
            db.execute('PRAGMA query_only=ON')
            db.execute('PRAGMA trusted_schema=OFF')
            db.execute('BEGIN')
            complete = db.execute('SELECT cursor,baseline,generation FROM state WHERE id=1').fetchone()
            if not complete or not complete[0] or complete[1:] != (None,None) or db.execute(
                    'SELECT 1 FROM recovery').fetchone():
                raise ValueError('incomplete WP4 sync')
            yield {name:self._read(db, name, rel) for name, rel in MATERIALS.items()}

    def _read(self, db, name, rel):
        key = 'stats_artifacts/'+rel
        rows = db.execute('SELECT sha256,artifact FROM archive WHERE logical_key=? AND server_available=1',
                          (key,)).fetchall()
        if len(rows) != 1:
            raise ValueError('missing or ambiguous ' + name)
        sha, metadata = rows[0]
        record = json.loads(metadata)
        path = self.root/'stats'/rel
        if path.resolve() != path or not path.is_file():
            raise ValueError('missing verified ' + name)
        raw = path.read_bytes()
        if (record.get('category') != 'stats_artifacts' or record.get('logical_key') != key
                or record.get('source_kind') != 'published_statistics' or record.get('sha256') != sha
                or len(raw) != record.get('size_bytes') or hashlib.sha256(raw).hexdigest() != sha):
            raise ValueError('invalid verified ' + name)
        return record, json.loads(raw)
