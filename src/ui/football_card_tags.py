"""Situation tags and effect sentences for plan steps 22D and 22E's card cycles.

Each cycle card shows a tag on its face (hand, shop, Playbook, the active-call
slot): gold while its effect applies on the current snap, dim while it doesn't,
plain outside a match. Comeback, Grows, Stays up, and Stronger when they convert
add the current count ("WHEN BEHIND +7", "GROWS +2", "STAYS UP +3", "1ST DOWNS
+1"). Tires is gold while it is your call in force.
The human only ever sees tags on their own cards: the rival's defense calls are
secret, and so is whether their effect fired (docs/rules/defense.md).
"""

from __future__ import annotations

from dataclasses import dataclass

from src.engine.football import FootballMatchState
from src.engine.football_card_effects import STAYS_UP_CAP, effect_reading, snap_situation
from src.engine.football_decks import FootballPlayDefinition, FootballSchemeDefinition
from src.engine.football_enums import FootballCardEffect, FootballTeamSide
from src.ui.style import CARD_TAG_OFF, CARD_TAG_ON, CARD_TAG_PLAIN

HUMAN_SIDE = FootballTeamSide.TEAM_A
RIVAL_SIDE = FootballTeamSide.TEAM_B

TAG_TEXT = {
    FootballCardEffect.LATER_DOWNS: "3RD & 4TH DOWN",
    FootballCardEffect.TWO_MINUTE: "LAST 2:00",
    FootballCardEffect.RED_ZONE: "RED ZONE",
    FootballCardEffect.COMEBACK: "WHEN BEHIND",
    FootballCardEffect.STRONG_EARLY: "1ST 3 SNAPS",
    FootballCardEffect.THIRD_DOWN: "3RD & 4TH DOWN",
    FootballCardEffect.GROWS: "GROWS",
    FootballCardEffect.PUNISHES_REPEATS: "REPEATS",
    FootballCardEffect.STAYS_UP: "STAYS UP",
    FootballCardEffect.FIRST_DOWNS: "1ST DOWNS",
    FootballCardEffect.TIRES: "TIRES",
}
# Tags that add their count once it is above 0 ("GROWS +2").
COUNTED_TAGS = frozenset((
    FootballCardEffect.COMEBACK,
    FootballCardEffect.GROWS,
    FootballCardEffect.STAYS_UP,
    FootballCardEffect.FIRST_DOWNS,
))

# One plain sentence each, for the hand tooltip and the inspect panels.
EFFECT_TEXT = {
    FootballCardEffect.LATER_DOWNS: (
        "On 3rd and 4th down both its players get +5 power; on 1st and 2nd down they get -5."
    ),
    FootballCardEffect.TWO_MINUTE: "In the last 2:00 of either half it uses half its clock time.",
    FootballCardEffect.RED_ZONE: (
        "Inside the rival's 20 its players' volatility is halved; anywhere else it is 25% higher."
    ),
    FootballCardEffect.COMEBACK: "Both its players get +1 power for every point your team trails by.",
    FootballCardEffect.STRONG_EARLY: (
        "Both its players get +3 power on the rival's first three snaps of the drive."
    ),
    FootballCardEffect.THIRD_DOWN: "Both its players get +3 power on 3rd and 4th down.",
    FootballCardEffect.GROWS: (
        "It gains +1 yard for each earlier time you ran it this game; a run of it that gains 0 "
        "yards or less resets that to 0."
    ),
    FootballCardEffect.PUNISHES_REPEATS: (
        "The rival loses 4 yards on any play of the same kind as their previous snap this drive."
    ),
    FootballCardEffect.STAYS_UP: (
        "Both its players get +1 power for each rival snap this drive since their last first "
        "down, up to +5."
    ),
    FootballCardEffect.FIRST_DOWNS: (
        "Both its players get +1 power for each first down the rival makes this drive."
    ),
    FootballCardEffect.TIRES: (
        "While it is your defense call, the rival's two players lose an extra half bar each snap."
    ),
}

ON = "on"
OFF = "off"
PLAIN = "plain"


@dataclass(frozen=True)
class CardTag:
    text: str
    state: str  # ON (gold), OFF (dim), or PLAIN (outside a match)


def tag_color(tag: CardTag):
    """Gold while the effect applies, dim while it doesn't, plain outside a match."""
    return CARD_TAG_ON if tag.state == ON else CARD_TAG_OFF if tag.state == OFF else CARD_TAG_PLAIN


def plain_tag(definition: FootballPlayDefinition | FootballSchemeDefinition | None) -> CardTag | None:
    """The tag outside a match (shop, Playbook), or None for a Common card."""
    effect = getattr(definition, "effect", None)
    return CardTag(TAG_TEXT[effect], PLAIN) if effect is not None else None


def _count(effect: FootballCardEffect, situation, play) -> int:
    """The count a counted tag shows (0 for none)."""
    if effect is FootballCardEffect.GROWS:
        return situation.grow_counts.get(play, 0)
    if effect is FootballCardEffect.STAYS_UP:
        return min(STAYS_UP_CAP, situation.snaps_since_first_down)
    if effect is FootballCardEffect.FIRST_DOWNS:
        return situation.drive_first_downs
    if effect is FootballCardEffect.COMEBACK:
        return max(0, -situation.margin)
    return 0


def _match_tag(effect: FootballCardEffect, match: FootballMatchState,
               offense: FootballTeamSide, live: bool, play=None) -> CardTag:
    text = TAG_TEXT[effect]
    if effect is FootballCardEffect.GROWS:
        # Your own runs are public, so the count shows whoever has the ball.
        count = _count(effect, snap_situation(match, offense), play)
        if count:
            text = f"{text} +{count}"
    if not live:
        return CardTag(text, OFF)
    conversion = match.conversion_team is not None
    situation = snap_situation(match, offense, is_conversion=conversion)
    reading = effect_reading(effect, situation, play)
    if effect in COUNTED_TAGS and effect is not FootballCardEffect.GROWS and reading.active:
        text = f"{text} +{_count(effect, situation, play)}"
    return CardTag(text, ON if reading.active else OFF)


def play_tag(definition: FootballPlayDefinition, match: FootballMatchState) -> CardTag | None:
    """The human's play card's tag in a match: live on their own snaps and tries."""
    if definition.effect is None:
        return None
    in_progress = match.status.value != "completed"
    live = in_progress and match.current_drive_defensive_scheme is not None and (
        match.conversion_team is HUMAN_SIDE
        if match.conversion_team is not None
        else match.possession is HUMAN_SIDE
    )
    return _match_tag(definition.effect, match, HUMAN_SIDE, live, definition.action)


def scheme_tag(definition: FootballSchemeDefinition, match: FootballMatchState, *,
               in_force: bool = False) -> CardTag | None:
    """The human's defense call's tag in a match: live for the rival's next snap
    while the human defends (choosing the call included). ``in_force`` marks the
    call in force (the active slot and the field label): a Tires call is gold
    only there, on the rival's snaps (not their try)."""
    if definition.effect is None:
        return None
    in_progress = match.status.value != "completed"
    live = in_progress and (
        match.conversion_team is RIVAL_SIDE
        if match.conversion_team is not None
        else match.possession is RIVAL_SIDE
    )
    if definition.effect is FootballCardEffect.TIRES:
        live = live and in_force and match.current_drive_defensive_scheme is definition.action
    return _match_tag(definition.effect, match, RIVAL_SIDE, live)


def effect_text(definition) -> str | None:
    effect = getattr(definition, "effect", None)
    return EFFECT_TEXT[effect] if effect is not None else None
