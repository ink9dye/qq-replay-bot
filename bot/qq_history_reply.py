"""QQ-only profile prose and score charts."""
from .card_search import CardReply
from .player_history import PlayerHistory, chart_png, number
from .reply_format import note, title


class HistoryText(str):
    def __new__(cls, lines, **summary):
        value = super().__new__(cls, '\n'.join(lines))
        value.summary = summary
        return value


def _score_line(rank, score):
    return ' · '.join(part for part in (f'#{rank}' if rank else '',
                                       f'{score:.0f} 分' if score is not None else '') if part)


def _recent_chart(player, stats, now):
    # chart_png drops the pre-game point, so retain it plus 50 results.
    chart_stats = dict(stats, points=stats['points'][-51:])
    return chart_png(player, chart_stats, now)


class QQPlayerHistory(PlayerHistory):
    def __init__(self, **kwargs):
        kwargs.setdefault('render', _recent_chart)
        super().__init__(**kwargs)

    def _history_text(self, player, sample, wins, losses, draws, user,
                      total_games, total_wins, rank, history_ok, errors):
        try:
            score = number(user.get('pt'))
        except (TypeError, ValueError):
            score = None
        lines = [title(player, '历史')]
        score_line = _score_line(rank, score)
        if score_line:
            lines.append(score_line)
        rate = wins / sample * 100 if sample else None
        if sample:
            record = f'{wins}胜 {losses}负' + (f' {draws}平' if draws else '')
            percentage = f'{rate:.1f}% ' if sample >= 10 else ''
            lines.append(f'最近{sample}局 {percentage}{record}')
        elif history_ok:
            lines.append('最近100局 —')
        if total_games:
            career = f' · {total_wins / total_games * 100:.1f}%' if 'athletic_win' in user else ''
            lines.append(f'生涯 {total_games:,} 场{career}')
        if errors or not history_ok or score is None or not rank or not total_games or 'athletic_win' not in user:
            lines.append(note('部分数据暂时取不到'))
        return HistoryText(lines, rank=rank, score=score, sample=sample, rate=rate)

    def _monthly_text(self, player, stats, now, historical, user, rank, score, errors):
        lines = [title(player, f'{now.month}月')]
        score_line = _score_line(rank, score)
        points = stats['points']
        delta = round(points[-1]) - round(points[0]) if points else None
        if score_line:
            if points:
                score_line += f'（月初 {points[0]:.0f}，{delta:+d}）'
            lines.append(score_line)
        percentage = f' · {stats["rate"]:.1f}%' if stats['rate'] is not None else ''
        lines.append(f'{"本月" if not historical else str(now.month) + "月"} {stats["count"]:,} 场{percentage}')
        if errors or score is None or not rank:
            lines.append(note('部分数据暂时取不到'))
        return HistoryText(lines, month=now.month, delta=delta)

    def _history_without_chart(self, text, history_ok):
        return text

    def _monthly_without_chart(self, text, now, historical):
        return text

    def _ready_reply(self, reply, text):
        if not isinstance(reply, CardReply):
            reply = CardReply(str(reply))
        reply.summary = text.summary
        reply.image_first = True
        return reply

    def _stale_note(self, minutes, elapsed):
        return '\n' + note(f'{minutes}分钟前的数据（萌卡接口刚才超时）')

    @staticmethod
    def _with_note(reply, message):
        result = PlayerHistory._with_note(reply, message)
        if isinstance(result, CardReply):
            result.summary = getattr(reply, 'summary', {})
            result.image_first = True
        return result
