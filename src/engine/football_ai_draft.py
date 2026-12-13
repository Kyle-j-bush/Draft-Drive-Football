"""Seeded AI drafting: coach- and deck-aware draft weights."""

from __future__ import annotations

import random
from dataclasses import replace

from src.engine.football_coaches import COACH_PAIR_OFFERS, FootballCoachPair
from src.engine.football_enums import (
    FOOTBALL_PLAY_MATCHUPS,
    FOOTBALL_SCHEME_MATCHUPS,
    FootballCardFamily,
    FootballPlayerPerkKind,
    FootballPosition,
)
from src.engine.football_player_catalog import FootballPlayerType, player_type_offer, roll_prospect
from src.engine.football_roster import FootballCoach, FootballRoster, FootballSpecialTeams

# Draft weights for one offered player (two specialists and a basic player).
DRAFT_BASE_WEIGHT = 1.0
DRAFT_BASIC_WEIGHT = 0.6
DRAFT_DECK_FIT_WEIGHT = 1.0  # the perk's families are among the coach's three best

_F, _K = FootballCardFamily, FootballPlayerPerkKind
# Perks whose trigger names one play or defense-call family. Every other perk is
# treated as mattering in each family its owner contributes to, except those in
# _PERK_FAMILIES.
_PERK_TRIGGER_FAMILY = {
    _K.MESH_READ: _F.TOSS_RUN,
    _K.ORBIT_BREAKAWAY: _F.SCREEN_PASS,
    _K.OUTLET_REPEAT: _F.SCREEN_PASS,
    _K.DOWNHILL: _F.INSIDE_RUN,
    _K.FALL_FORWARD: _F.INSIDE_RUN,
    _K.CONTESTED_CATCH: _F.DEEP_PASS,
    _K.MOVE_THE_STICKS: _F.SCREEN_PASS,
    _K.RELEASE_READ: _F.PA_PASS,
    _K.TEMPO_READ: _F.OPTION,
    _K.FOUR_MINUTE_DRILL: _F.INSIDE_RUN,
    _K.SCREEN_WALL: _F.PA_PASS,
    _K.DEEP_LOCK: _F.DEEP_PASS,
    _K.SAFETY_BLITZ: _F.OPTION,
}
# Perks that help on calls their owner is not part of: Inspire lifts the other
# defender on every call; Sideline Help works only on calls without its CB.
_PERK_FAMILIES = {
    _K.INSPIRE: frozenset(_F),
    _K.SIDELINE_HELP: frozenset(
        family for family in _F
        if FootballPosition.CORNERBACKS not in FOOTBALL_SCHEME_MATCHUPS[family][0]
    ),
}


def draft_roster(rng: random.Random, team_name: str) -> FootballRoster:
    """An AI team's draft on ``rng``: a seeded coach pair, then one weighted pick
    from each position's three-type offer, each rolling the draft spread. No
    difficulty offset is applied."""
    if not isinstance(rng, random.Random):
        raise ValueError("An AI draft requires a random.Random instance.")
    if not isinstance(team_name, str) or not team_name.strip():
        raise ValueError("Opponent team name must be a non-empty string.")
    coach_pair = rng.choice(COACH_PAIR_OFFERS)
    players = {}
    for position in FootballPosition:
        offer = player_type_offer(position, rng)
        weights = [draft_weight(item, coach_pair) for item in offer]
        selected_type = rng.choices(offer, weights)[0]
        players[position] = roll_prospect(
            selected_type, rng, name=f"{team_name} {selected_type.name}",
        )
    return FootballRoster(
        team_name=team_name,
        players=players,
        coach=FootballCoach(f"{coach_pair.offense.name} / {coach_pair.defense.name}"),
        special_teams=FootballSpecialTeams(f"{team_name} Special Teams"),
        coach_assignment=coach_pair.assignment,
    )


def with_power_bonus(roster: FootballRoster, bonus: float) -> FootballRoster:
    """Every player's power plus ``bonus`` (difficulty offset, playoff step)."""
    if not bonus:
        return roster
    players = {
        position: replace(player, power=player.power + bonus)
        for position, player in roster.players.items()
    }
    return replace(roster, players=players)


def _perk_families(player_type: FootballPlayerType) -> frozenset[FootballCardFamily]:
    """The families where a specialist's perk can matter.

    A perk whose trigger names one family matters only there; the rest work in
    every family the player contributes to.
    """
    perk = player_type.perk
    if perk is None:
        return frozenset()
    if perk.kind in _PERK_TRIGGER_FAMILY:
        return frozenset((_PERK_TRIGGER_FAMILY[perk.kind],))
    if perk.kind in _PERK_FAMILIES:
        return _PERK_FAMILIES[perk.kind]
    offense = player_type.position in (
        FootballPosition.QB, FootballPosition.RB, FootballPosition.WR, FootballPosition.O_LINE,
    )
    families = []
    for family in FootballCardFamily:
        contributors = (
            FOOTBALL_PLAY_MATCHUPS[family][0] if offense else FOOTBALL_SCHEME_MATCHUPS[family][0]
        )
        if player_type.position not in contributors:
            continue
        families.append(family)
    return frozenset(families)


def _coach_families(pair: FootballCoachPair, offense: bool) -> frozenset[FootballCardFamily]:
    """The three families whose contributors this coach pair boosts most (deck tilt)."""
    coach = pair.offense if offense else pair.defense
    scored = []
    for index, family in enumerate(FootballCardFamily):
        contributors = (
            FOOTBALL_PLAY_MATCHUPS[family][0] if offense else FOOTBALL_SCHEME_MATCHUPS[family][0]
        )
        scored.append((sum(coach.position_modifiers[position] for position in contributors), -index, family))
    scored.sort(reverse=True)
    return frozenset(family for _, _, family in scored[:3])


def draft_weight(
    candidate: FootballPlayerType,
    coach_pair: FootballCoachPair,
) -> float:
    """How much the AI likes one offered player.

    It favors perks that fit the families its coach pair tilts its deck toward.
    The pick itself is a seeded weighted choice, so drafts still vary.
    """
    if not candidate.specialist:
        return DRAFT_BASIC_WEIGHT
    weight = DRAFT_BASE_WEIGHT
    offense = candidate.position in (
        FootballPosition.QB, FootballPosition.RB, FootballPosition.WR, FootballPosition.O_LINE,
    )
    if _perk_families(candidate) & _coach_families(coach_pair, offense):
        weight += DRAFT_DECK_FIT_WEIGHT
    return weight
