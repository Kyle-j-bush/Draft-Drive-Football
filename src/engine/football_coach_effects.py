"""Plan step 22F's situational coach upgrades, read from public match facts.

Halftime Adjustments (power), Go-For-It Coach, Multiple Looks, and Identity
Offense / Defense (yards) depend only on the score, the down, this drive's history,
the owned decks, and the owned upgrades, never on the defense's call, so the same
numbers go into the blind estimate (YDS LIVE and every AI offensive choice) and
resolution (``football_estimates.calculate_match_play_estimate``). Go-For-It's free
4th-down snap is in ``football_fatigue``; Next Man Up / Deep Rotation's power floor
in ``football_rules.coach_power_floor``. Everything is rebuilt from match events;
nothing is saved.
"""

from __future__ import annotations

from src.engine.football import FootballMatchState
from src.engine.football_decks import DEFENSIVE_SCHEME_CATALOG, OFFENSIVE_PLAY_CATALOG
from src.engine.football_enums import (
    PASS_FAMILIES,
    RUN_FAMILIES,
    FootballCoachUpgradeEffect,
    FootballCoachUpgradeKind,
    FootballTeamSide,
    OffensivePlayAction,
)
from src.engine.football_rules import (
    IDENTITY_MIN_COPIES,
    MAX_FAMILY_VARIETY_YARDS,
    coach_upgrade_magnitude,
)

K = FootballCoachUpgradeKind


def _upgrades(state: FootballMatchState, side: FootballTeamSide) -> tuple[FootballCoachUpgradeEffect, ...]:
    return state.team_a_coach_upgrades if side is FootballTeamSide.TEAM_A else state.team_b_coach_upgrades


def _other(side: FootballTeamSide) -> FootballTeamSide:
    return FootballTeamSide.TEAM_B if side is FootballTeamSide.TEAM_A else FootballTeamSide.TEAM_A


def halftime_margin(state: FootballMatchState, side: FootballTeamSide) -> int | None:
    """``side``'s score minus the rival's when the 1st half ended (the first event
    whose snapshot is in period 2 or later), or None while the 1st half goes on."""
    for event in state.match_events:
        if event.period >= 2:
            own, other = event.team_a_score, event.team_b_score
            return own - other if side is FootballTeamSide.TEAM_A else other - own
    return None


def halftime_power(state: FootballMatchState, side: FootballTeamSide) -> float:
    """Halftime Adjustments: flat power for each of ``side``'s players, from the 2nd
    half on (overtime included) when ``side`` trailed as the 1st half ended. It is
    set then and stays on whatever the score does later."""
    bonus = coach_upgrade_magnitude(_upgrades(state, side), K.HALFTIME_TRAILING_POWER)
    if not bonus or state.period < 2:
        return 0.0
    margin = halftime_margin(state, side)
    return bonus if margin is not None and margin < 0 else 0.0


def _owned_family_kinds(deck, catalog) -> tuple[int, int]:
    """(run, pass) copies among a deck's owned cards from ``catalog`` (plays by
    their family, defense calls by the family they stop); others don't count."""
    runs = passes = 0
    if deck is None:
        return 0, 0
    for card in deck.owned:
        definition = catalog.get(card.card_id)
        if definition is None:
            continue
        if definition.family in RUN_FAMILIES:
            runs += 1
        elif definition.family in PASS_FAMILIES:
            passes += 1
    return runs, passes


def identity_kinds(state: FootballMatchState, side: FootballTeamSide, *, offense: bool) -> tuple[bool, bool]:
    """(runs on, passes on) of ``side``'s Identity Offense (its offensive deck) or
    Identity Defense (its defense calls): 6 or more owned copies of that kind."""
    if offense:
        deck = state.team_a_offense_deck if side is FootballTeamSide.TEAM_A else state.team_b_offense_deck
        runs, passes = _owned_family_kinds(deck, OFFENSIVE_PLAY_CATALOG)
    else:
        deck = state.team_a_defense_deck if side is FootballTeamSide.TEAM_A else state.team_b_defense_deck
        runs, passes = _owned_family_kinds(deck, DEFENSIVE_SCHEME_CATALOG)
    return runs >= IDENTITY_MIN_COPIES, passes >= IDENTITY_MIN_COPIES


def drive_families_run(state: FootballMatchState, side: FootballTeamSide) -> int:
    """Different play families ``side``'s offense has run this drive (no tries,
    no Challenge-overturned snaps; halftime ends a drive)."""
    from src.engine.football_perk_context import perk_history

    return len({snap.family for snap in perk_history(state).drive_snaps(side)})


def coach_play_yards(
    state: FootballMatchState,
    play: OffensivePlayAction,
    offense_side: FootballTeamSide,
    *,
    is_conversion: bool = False,
) -> float:
    """Both teams' situational coach-upgrade yards on ``offense_side``'s ``play``:
    Go-For-It Coach (4th down, not a try), Multiple Looks, Identity Offense (all
    for the offense), and Identity Defense (against it). Added with the perks'
    yards, before the coach family multiplier and the -5 to 25 cap."""
    offense = _upgrades(state, offense_side)
    defense = _upgrades(state, _other(offense_side))
    family = OFFENSIVE_PLAY_CATALOG[play.value].family
    is_run = family in RUN_FAMILIES
    yards = 0.0
    fourth = coach_upgrade_magnitude(offense, K.FOURTH_DOWN_PLAY)
    if fourth and not is_conversion and state.down == 4:
        yards += fourth
    variety = coach_upgrade_magnitude(offense, K.FAMILY_VARIETY_YARDS)
    if variety:
        yards += min(MAX_FAMILY_VARIETY_YARDS, variety * drive_families_run(state, offense_side))
    identity = coach_upgrade_magnitude(offense, K.OFFENSIVE_IDENTITY_YARDS)
    if identity:
        runs, passes = identity_kinds(state, offense_side, offense=True)
        if runs if is_run else passes:
            yards += identity
    stop = coach_upgrade_magnitude(defense, K.DEFENSIVE_IDENTITY_YARDS)
    if stop:
        runs, passes = identity_kinds(state, _other(offense_side), offense=False)
        if runs if is_run else passes:
            yards -= stop
    return yards
