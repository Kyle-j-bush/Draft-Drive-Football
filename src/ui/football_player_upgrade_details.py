"""Formatting for player-upgrade projections and pending effects."""

from src.engine.football_shop_models import FootballUpgradeStat
from src.ui.football_player_draft_view import _draft_percentage
from src.ui.stat_text import format_power


def stat_value(stat: FootballUpgradeStat, value: float) -> str:
    value = round(value, 8)
    if stat is FootballUpgradeStat.POWER:
        return format_power(value)
    return _draft_percentage(value)


