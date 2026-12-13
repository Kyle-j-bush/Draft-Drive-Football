"""Situational card effects (plan step 22D): what a play's or defense call's effect
does on one snap.

Every effect reads only the snap's situation (down, clock, score, field position,
the offense's snap number in the drive), never a random stream or anything saved.
A play's effect depends only on things both teams know, so it is part of the
blind estimate (YDS LIVE, every AI offensive choice) as well as resolution. A
defense call's effect is applied only with the real call (resolution and the
defense's own reasoning), so the offense never learns it: it adds no perk
activation, callout, strip text, or Play Log line.

Rules: docs/rules/plays.md and docs/rules/defense.md.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import ceil

from src.engine.football import FootballMatchState
from src.engine.football_decks import DEFENSIVE_SCHEME_CATALOG, OFFENSIVE_PLAY_CATALOG
from src.engine.football_enums import (
    DefensiveSchemeAction,
    FootballCardEffect,
    FootballCoachUpgradeEffect,
    FootballTeamSide,
    OffensivePlayAction,
)

# Later downs: both players -5 power on 1st and 2nd down, +5 on 3rd and 4th.
LATER_DOWNS_POWER = 5.0
# Two-minute: half the play's clock (rounded up) in the last 2:00 of either half.
TWO_MINUTE_WINDOW_SECONDS = 120
TWO_MINUTE_CLOCK_SCALE = 0.5
# Red zone: inside the rival's 20 (20 yards or fewer to the goal line).
RED_ZONE_YARDS = 20.0
RED_ZONE_VOLATILITY = 0.5
OUTSIDE_RED_ZONE_VOLATILITY = 1.25
# Comeback: +1 power per point the offense trails by, no cap.
COMEBACK_POWER_PER_POINT = 1.0
# Defense: +3 power to both players on the rival's first 3 snaps of the drive /
# on 3rd and 4th down.
STRONG_EARLY_SNAPS = 3
STRONG_EARLY_POWER = 3.0
THIRD_DOWN_POWER = 3.0

GOAL_LINE_YARDS = 100.0

# Defense-call effects whose firing would reveal the call (and its family): all of
# them. Like ``scheme_keyed_defense`` for perks, nothing about them is ever shown
# to the offense (football_perk_context.SCHEME_KEYED_CARD_EFFECTS points here).
SCHEME_KEYED_CARD_EFFECTS = frozenset(
    effect for effect in FootballCardEffect if effect.defensive
)


@dataclass(frozen=True)
class FootballSnapSituation:
    """What a card effect reads about one snap, before it is played."""

    down: int
    is_conversion: bool
    period: int
    game_clock_seconds: int
    margin: int  # the offense's score minus the defense's
    field_position: float  # yards from the offense's own goal line
    drive_snap: int  # the offense's snap number in this drive (1 = its first)


@dataclass(frozen=True)
class FootballCardEffectReading:
    """One effect on one snap: whether it applies (gold tag) and its numbers."""

    active: bool
    power: float = 0.0  # added to each of the card's two players, before energy
    volatility_scale: float = 1.0  # multiplies the offense players' volatility
    clock_scale: float = 1.0  # multiplies the play's clock (rounded up)


NO_READING = FootballCardEffectReading(False)


def snap_situation(
    state: FootballMatchState,
    offense_side: FootballTeamSide | None = None,
    *,
    is_conversion: bool = False,
) -> FootballSnapSituation:
    """The situation of ``offense_side``'s next snap (default: the team with the
    ball) in ``state``."""
    from src.engine.football_perk_context import perk_history

    side = offense_side or state.possession
    own, other = (
        (state.team_a_score, state.team_b_score)
        if side is FootballTeamSide.TEAM_A
        else (state.team_b_score, state.team_a_score)
    )
    return FootballSnapSituation(
        down=state.down,
        is_conversion=is_conversion,
        period=state.period,
        game_clock_seconds=state.game_clock_seconds,
        margin=own - other,
        field_position=state.offense_field_position,
        drive_snap=len(perk_history(state).drive_snaps(side)) + 1,
    )


def effect_reading(
    effect: FootballCardEffect | None, situation: FootballSnapSituation,
) -> FootballCardEffectReading:
    """What ``effect`` does on the snap ``situation`` describes."""
    if effect is None:
        return NO_READING
    if effect is FootballCardEffect.LATER_DOWNS:
        if situation.is_conversion:
            return NO_READING  # a try: no change
        late = situation.down >= 3
        return FootballCardEffectReading(late, LATER_DOWNS_POWER if late else -LATER_DOWNS_POWER)
    if effect is FootballCardEffect.TWO_MINUTE:
        # Regulation only (overtime has no clock); a try uses no clock anyway.
        if (
            not situation.is_conversion
            and situation.period <= 2
            and situation.game_clock_seconds <= TWO_MINUTE_WINDOW_SECONDS
        ):
            return FootballCardEffectReading(True, clock_scale=TWO_MINUTE_CLOCK_SCALE)
        return NO_READING
    if effect is FootballCardEffect.RED_ZONE:
        inside = GOAL_LINE_YARDS - situation.field_position <= RED_ZONE_YARDS
        return FootballCardEffectReading(
            inside,
            volatility_scale=RED_ZONE_VOLATILITY if inside else OUTSIDE_RED_ZONE_VOLATILITY,
        )
    if effect is FootballCardEffect.COMEBACK:
        if situation.margin < 0:
            return FootballCardEffectReading(True, -situation.margin * COMEBACK_POWER_PER_POINT)
        return NO_READING
    if effect is FootballCardEffect.STRONG_EARLY:
        # Tries are not snaps.
        if not situation.is_conversion and situation.drive_snap <= STRONG_EARLY_SNAPS:
            return FootballCardEffectReading(True, STRONG_EARLY_POWER)
        return NO_READING
    if effect is FootballCardEffect.THIRD_DOWN:
        if not situation.is_conversion and situation.down >= 3:
            return FootballCardEffectReading(True, THIRD_DOWN_POWER)
        return NO_READING
    raise ValueError(f"Unsupported card effect: {effect!r}")


def card_effect(card_id: str, *, offensive: bool) -> FootballCardEffect | None:
    """The effect of a play (``offensive``) or defense-call card id, or None."""
    catalog = OFFENSIVE_PLAY_CATALOG if offensive else DEFENSIVE_SCHEME_CATALOG
    definition = catalog.get(card_id)
    return definition.effect if definition is not None else None


def play_reading(
    play: OffensivePlayAction, situation: FootballSnapSituation,
) -> FootballCardEffectReading:
    return effect_reading(OFFENSIVE_PLAY_CATALOG[play.value].effect, situation)


def scheme_reading(
    scheme: DefensiveSchemeAction, situation: FootballSnapSituation,
) -> FootballCardEffectReading:
    return effect_reading(DEFENSIVE_SCHEME_CATALOG[scheme.value].effect, situation)


def scaled_play_clock(seconds: int, reading: FootballCardEffectReading) -> int:
    """A play's clock after its effect: half (rounded up) for two-minute plays."""
    if reading.clock_scale == 1.0:
        return seconds
    return max(1, ceil(seconds * reading.clock_scale))


def play_clock_seconds(
    play: OffensivePlayAction,
    upgrades: tuple[FootballCoachUpgradeEffect, ...],
    situation: FootballSnapSituation,
) -> int:
    """The play's card clock with the offense's coach clock upgrades, then its
    effect (the clock step of resolution before Hurry-Up Captain and added
    seconds). Incomplete passes keep their fixed 5 seconds."""
    from src.engine.football_clock import adjusted_offensive_play_clock_seconds

    seconds = adjusted_offensive_play_clock_seconds(
        OFFENSIVE_PLAY_CATALOG[play.value].clock_seconds, upgrades,
    )
    return scaled_play_clock(seconds, play_reading(play, situation))


def two_minute_clock_applies(period: int, game_clock_seconds: int) -> bool:
    """Whether a two-minute play snapped at this period and clock uses half time."""
    return period <= 2 and game_clock_seconds <= TWO_MINUTE_WINDOW_SECONDS
