"""Football card definitions and the run's initial playbook."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from types import MappingProxyType

from src.engine.football import FootballCardCopy
from src.engine.football_enums import (
    DEFENSIVE_SCHEME_FAMILIES,
    DefensiveSchemeAction,
    FootballBonusCardAction,
    FootballCardEffect,
    FootballCardFamily,
    FootballPosition,
    matchup_for_play,
    matchup_for_scheme,
    OFFENSIVE_PLAY_FAMILIES,
    OffensivePlayAction,
)

@dataclass(frozen=True)
class FootballBonusCardDefinition:
    action: FootballBonusCardAction
    name: str
    description: str
    # Energy cards: bars back for all eight players of the team that plays it, on
    # top of the bar every bonus card gives both teams (``football_fatigue``).
    offense_bars: int = 0

    @property
    def card_id(self) -> str:
        return self.action.value


@dataclass(frozen=True)
class FootballPlayDefinition:
    action: OffensivePlayAction
    name: str
    description: str
    contributors: tuple[FootballPosition, ...]
    family: FootballCardFamily
    base_yards: float
    clock_seconds: int
    # A situational effect (plan step 22D); None on the Common cards.
    effect: FootballCardEffect | None = None

    @property
    def card_id(self) -> str:
        return self.action.value

    def __post_init__(self) -> None:
        if not isinstance(self.action, OffensivePlayAction):
            raise ValueError("Play definition action must be an OffensivePlayAction.")
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Play definition name must be a non-empty string.")
        if not isinstance(self.description, str) or not self.description.strip():
            raise ValueError("Play definition description must be a non-empty string.")
        if not isinstance(self.family, FootballCardFamily):
            raise ValueError("Play definition family must be a FootballCardFamily.")
        if self.family is not OFFENSIVE_PLAY_FAMILIES[self.action]:
            raise ValueError("Play definition family does not match its action.")
        if not isinstance(self.contributors, tuple) or not self.contributors or any(
            not isinstance(position, FootballPosition)
            for position in self.contributors
        ):
            raise ValueError("Play contributors must be a non-empty position tuple.")
        if self.contributors != matchup_for_play(self.action)[0]:
            raise ValueError("Play contributors must match their family's matchup.")
        if isinstance(self.base_yards, bool) or not isinstance(
            self.base_yards, (int, float)
        ) or not isfinite(self.base_yards):
            raise ValueError("Play base yards must be finite.")
        if isinstance(self.clock_seconds, bool) or not isinstance(
            self.clock_seconds, int
        ) or self.clock_seconds <= 0:
            raise ValueError("Play clock duration must be a positive integer.")
        if self.effect is not None and (
            not isinstance(self.effect, FootballCardEffect) or self.effect.defensive
        ):
            raise ValueError("A play's effect must be an offensive FootballCardEffect.")


@dataclass(frozen=True)
class FootballSchemeDefinition:
    action: DefensiveSchemeAction
    name: str
    description: str
    contributors: tuple[FootballPosition, ...]
    family: FootballCardFamily
    counters: frozenset[OffensivePlayAction]
    effect: FootballCardEffect | None = None  # plan step 22D; None on the Commons

    @property
    def card_id(self) -> str:
        return self.action.value

    def __post_init__(self) -> None:
        if not isinstance(self.action, DefensiveSchemeAction):
            raise ValueError("Scheme definition action must be a DefensiveSchemeAction.")
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Scheme definition name must be a non-empty string.")
        if not isinstance(self.description, str) or not self.description.strip():
            raise ValueError("Scheme definition description must be a non-empty string.")
        if not isinstance(self.family, FootballCardFamily):
            raise ValueError("Scheme definition family must be a FootballCardFamily.")
        if self.family is not DEFENSIVE_SCHEME_FAMILIES[self.action]:
            raise ValueError("Scheme definition family does not match its action.")
        if not isinstance(self.contributors, tuple) or not self.contributors or any(
            not isinstance(position, FootballPosition)
            for position in self.contributors
        ):
            raise ValueError("Scheme contributors must be a non-empty position tuple.")
        if not isinstance(self.counters, frozenset) or any(
            not isinstance(play, OffensivePlayAction) for play in self.counters
        ):
            raise ValueError("Scheme counters must be an immutable set of offensive plays.")
        contributors, counters = matchup_for_scheme(self.action)
        if self.contributors != contributors or self.counters != counters:
            raise ValueError("Scheme contributors and counters must match its family.")
        if self.effect is not None and (
            not isinstance(self.effect, FootballCardEffect) or not self.effect.defensive
        ):
            raise ValueError("A defense call's effect must be a defensive FootballCardEffect.")


def _play(
    action: OffensivePlayAction,
    name: str,
    description: str,
    base_yards: float,
    clock_seconds: int,
    effect: FootballCardEffect | None = None,
) -> FootballPlayDefinition:
    contributors, _ = matchup_for_play(action)
    return FootballPlayDefinition(
        action,
        name,
        description,
        contributors,
        OFFENSIVE_PLAY_FAMILIES[action],
        base_yards,
        clock_seconds,
        effect,
    )


def _scheme(
    action: DefensiveSchemeAction,
    name: str,
    description: str,
    effect: FootballCardEffect | None = None,
) -> FootballSchemeDefinition:
    contributors, counters = matchup_for_scheme(action)
    return FootballSchemeDefinition(
        action,
        name,
        description,
        contributors,
        DEFENSIVE_SCHEME_FAMILIES[action],
        counters,
        effect,
    )


OFFENSIVE_PLAY_CATALOG = MappingProxyType(
    {
        definition.card_id: definition
        for definition in (
            _play(
                OffensivePlayAction.TOSS_RUN,
                "Toss Run",
                "The quarterback pitches to the back, who races for the edge.",
                6.4,
                22,
            ),
            _play(
                OffensivePlayAction.POWER_TOSS,
                "Power Toss",
                "The back follows pulling linemen around the edge before turning upfield.",
                6.8,
                24,
            ),
            _play(
                OffensivePlayAction.JET_SWEEP,
                "Jet Sweep",
                "A fast handoff sweeps toward the edge behind the run block.",
                6.2,
                17,
            ),
            _play(
                OffensivePlayAction.PITCH_SWEEP,
                "Pitch Sweep",
                "A quick pitch gets the back outside before the edge can set.",
                6.6,
                20,
            ),
            _play(
                OffensivePlayAction.STRETCH_TOSS,
                "Stretch Toss",
                "The back stretches the toss wide and cuts back against the pursuit.",
                7.0,
                23,
            ),
            _play(
                OffensivePlayAction.CRACK_TOSS,
                "Crack Toss",
                "Receivers crack down on the edge as the back turns the corner.",
                7.2,
                25,
            ),
            _play(
                OffensivePlayAction.READ_OPTION,
                "Read Option",
                "The quarterback reads the end and keeps it or hands it off.",
                6.7,
                22,
            ),
            _play(
                OffensivePlayAction.ZONE_READ,
                "Zone Read",
                "The line zone-blocks while the quarterback reads the backside end.",
                6.9,
                21,
            ),
            _play(
                OffensivePlayAction.SPEED_OPTION,
                "Speed Option",
                "The quarterback attacks the edge and pitches at the last moment.",
                7.5,
                23,
            ),
            _play(
                OffensivePlayAction.QB_SNEAK,
                "Quarterback Sneak",
                "A short, direct push behind the center.",
                5.1,
                17,
            ),
            _play(
                OffensivePlayAction.BOOTLEG_KEEPER,
                "Bootleg Keeper",
                "The quarterback fakes the handoff, rolls out, and keeps it.",
                7.3,
                24,
            ),
            _play(
                OffensivePlayAction.QB_KEEPER_PA,
                "Keeper off Play-Action",
                "The quarterback keeps the ball after the defense honors the run fake.",
                7.1,
                23,
            ),
            _play(
                OffensivePlayAction.RB_RUN,
                "Inside Run",
                "O-line and running back press the interior gap.",
                5.8,
                21,
            ),
            _play(
                OffensivePlayAction.INSIDE_ZONE,
                "Inside Zone",
                "The back presses the interior zone and follows the line's block.",
                6.0,
                20,
            ),
            _play(
                OffensivePlayAction.COUNTER_RUN,
                "Counter Run",
                "The offense misdirects the front before pulling into the run lane.",
                6.6,
                23,
            ),
            _play(
                OffensivePlayAction.POWER_RUN,
                "Power Run",
                "A pulling guard leads the back straight into the hole.",
                6.4,
                22,
            ),
            _play(
                OffensivePlayAction.TRAP_RUN,
                "Trap Run",
                "The line lets a defender through, then traps him as the back hits the gap.",
                6.2,
                18,
            ),
            _play(
                OffensivePlayAction.DRAW_PLAY,
                "Draw Play",
                "The line shows pass, then the back takes a delayed handoff inside.",
                6.3,
                21,
            ),
            _play(
                OffensivePlayAction.SCREEN_PASS,
                "Screen Pass",
                "The back and receiver set up a short throw behind the rush.",
                5.7,
                24,
            ),
            _play(
                OffensivePlayAction.BUBBLE_SCREEN,
                "Bubble Screen",
                "A quick screen puts the receiver in space outside.",
                6.2,
                19,
            ),
            _play(
                OffensivePlayAction.TUNNEL_SCREEN,
                "Tunnel Screen",
                "The receiver catches behind the line as blockers seal the rush.",
                6.4,
                23,
            ),
            _play(
                OffensivePlayAction.RB_SCREEN,
                "Running Back Screen",
                "The back slips into the flat behind the releasing line.",
                6.0,
                22,
            ),
            _play(
                OffensivePlayAction.WR_SCREEN,
                "Wide Receiver Screen",
                "A quick throw sends the receiver toward open perimeter space.",
                6.3,
                20,
            ),
            _play(
                OffensivePlayAction.DELAY_SCREEN,
                "Delay Screen",
                "The offense invites pressure before releasing a screen outside.",
                6.8,
                27,
            ),
            _play(
                OffensivePlayAction.PA_PASS,
                "Play-Action Pass",
                "The line sells the run before the receiver breaks open.",
                6.7,
                28,
            ),
            _play(
                OffensivePlayAction.BOOT_FLOOD,
                "Boot Flood",
                "A run fake opens the flood as receivers stretch the levels.",
                7.9,
                30,
            ),
            _play(
                OffensivePlayAction.POST_WHEEL,
                "Post-Wheel",
                "A run fake opens a layered post and wheel route combination.",
                8.7,
                31,
            ),
            _play(
                OffensivePlayAction.PA_CROSSER,
                "Play-Action Crosser",
                "The line sells the handoff and a receiver crosses behind the linebackers.",
                8.1,
                29,
            ),
            _play(
                OffensivePlayAction.PA_DIG,
                "Play-Action Dig",
                "The run fake pulls the linebackers up and the receiver digs in behind them.",
                7.7,
                28,
            ),
            _play(
                OffensivePlayAction.MAX_PROTECT_SHOT,
                "Max-Protect Shot",
                "The line holds up a full protection while the receiver runs a long route.",
                8.9,
                32,
            ),
            _play(
                OffensivePlayAction.DEEP_PASS,
                "Deep Pass",
                "Quarterback and receiver challenge coverage downfield.",
                11.2,
                28,
            ),
            _play(
                OffensivePlayAction.GO_ROUTE,
                "Go Route",
                "The receiver pushes vertically for a deep sideline throw.",
                11.7,
                32,
            ),
            _play(
                OffensivePlayAction.POST_ROUTE,
                "Post Route",
                "The receiver breaks toward the deep middle for a vertical throw.",
                12.2,
                32,
            ),
            _play(
                OffensivePlayAction.CORNER_ROUTE,
                "Corner Route",
                "The receiver bends toward the deep sideline away from coverage.",
                12.4,
                33,
            ),
            _play(
                OffensivePlayAction.DOUBLE_MOVE,
                "Double Move",
                "The receiver sells a short break before accelerating downfield.",
                12.7,
                35,
            ),
            _play(
                OffensivePlayAction.GO_BALL,
                "Go Ball",
                "The quarterback attacks deep space with a vertical throw.",
                13.2,
                34,
            ),
            # Plan step 22D: each uses its family's average Common base yards and
            # clock (FAMILY_AVERAGE_PLAYS in the tests), so the effect is the only
            # difference.
            _play(
                OffensivePlayAction.THIRD_DOWN_TOSS,
                "Third-Down Toss",
                "The back takes a late-down pitch wide when the defense sits inside.",
                6.7,
                22,
                FootballCardEffect.LATER_DOWNS,
            ),
            _play(
                OffensivePlayAction.HURRY_UP_SWEEP,
                "Hurry-Up Sweep",
                "A no-huddle sweep that gets the back to the sideline fast.",
                6.7,
                22,
                FootballCardEffect.TWO_MINUTE,
            ),
            _play(
                OffensivePlayAction.GOAL_LINE_PITCH,
                "Goal-Line Pitch",
                "A tight pitch to the edge built for the short field.",
                6.7,
                22,
                FootballCardEffect.RED_ZONE,
            ),
            _play(
                OffensivePlayAction.COMEBACK_SWEEP,
                "Comeback Sweep",
                "The back runs harder to the edge with the game slipping away.",
                6.7,
                22,
                FootballCardEffect.COMEBACK,
            ),
            _play(
                OffensivePlayAction.SHORT_YARDAGE_KEEPER,
                "Short-Yardage Keeper",
                "The quarterback keeps it on a late down to grind out the line to gain.",
                6.8,
                22,
                FootballCardEffect.LATER_DOWNS,
            ),
            _play(
                OffensivePlayAction.HURRY_UP_OPTION,
                "Hurry-Up Option",
                "A quick option read run from the no-huddle.",
                6.8,
                22,
                FootballCardEffect.TWO_MINUTE,
            ),
            _play(
                OffensivePlayAction.GOAL_LINE_OPTION,
                "Goal-Line Option",
                "A tight option read that attacks the goal line.",
                6.8,
                22,
                FootballCardEffect.RED_ZONE,
            ),
            _play(
                OffensivePlayAction.RALLY_OPTION,
                "Rally Option",
                "The quarterback takes the option into his own hands to rally the team.",
                6.8,
                22,
                FootballCardEffect.COMEBACK,
            ),
            _play(
                OffensivePlayAction.FOURTH_DOWN_DIVE,
                "Fourth-Down Dive",
                "The back dives behind the line when the yards matter most.",
                6.2,
                21,
                FootballCardEffect.LATER_DOWNS,
            ),
            _play(
                OffensivePlayAction.HURRY_UP_DRAW,
                "Hurry-Up Draw",
                "A quick draw from the no-huddle that keeps the clock moving fast.",
                6.2,
                21,
                FootballCardEffect.TWO_MINUTE,
            ),
            _play(
                OffensivePlayAction.GOAL_LINE_PLUNGE,
                "Goal-Line Plunge",
                "The line fires low and the back plunges for the short field.",
                6.2,
                21,
                FootballCardEffect.RED_ZONE,
            ),
            _play(
                OffensivePlayAction.RALLY_RUN,
                "Rally Run",
                "The line and back dig in harder the further behind the team falls.",
                6.2,
                21,
                FootballCardEffect.COMEBACK,
            ),
            _play(
                OffensivePlayAction.THIRD_DOWN_SCREEN,
                "Third-Down Screen",
                "A late-down screen that lets the rush run past the back.",
                6.2,
                23,
                FootballCardEffect.LATER_DOWNS,
            ),
            _play(
                OffensivePlayAction.HURRY_UP_SCREEN,
                "Hurry-Up Screen",
                "A quick no-huddle screen to the sideline.",
                6.2,
                23,
                FootballCardEffect.TWO_MINUTE,
            ),
            _play(
                OffensivePlayAction.RED_ZONE_SCREEN,
                "Red-Zone Screen",
                "A tight screen with blockers set for the short field.",
                6.2,
                23,
                FootballCardEffect.RED_ZONE,
            ),
            _play(
                OffensivePlayAction.COMEBACK_SCREEN,
                "Comeback Screen",
                "The back and receiver push harder after the catch when the team trails.",
                6.2,
                23,
                FootballCardEffect.COMEBACK,
            ),
            _play(
                OffensivePlayAction.THIRD_DOWN_PLAY_ACTION,
                "Third-Down Play Fake",
                "A late-down run fake that catches the defense crowding the line.",
                8.0,
                30,
                FootballCardEffect.LATER_DOWNS,
            ),
            _play(
                OffensivePlayAction.HURRY_UP_BOOT,
                "Hurry-Up Boot",
                "A quick bootleg from the no-huddle toward the sideline.",
                8.0,
                30,
                FootballCardEffect.TWO_MINUTE,
            ),
            _play(
                OffensivePlayAction.RED_ZONE_PLAY_ACTION,
                "Red-Zone Play-Action",
                "A short-field run fake with a tight throwing window.",
                8.0,
                30,
                FootballCardEffect.RED_ZONE,
            ),
            _play(
                OffensivePlayAction.COMEBACK_PLAY_ACTION,
                "Comeback Play Fake",
                "The line sells the fake harder the further behind the team falls.",
                8.0,
                30,
                FootballCardEffect.COMEBACK,
            ),
            _play(
                OffensivePlayAction.THIRD_AND_LONG_SHOT,
                "Third-and-Long Shot",
                "A late-down shot downfield when the defense expects it least.",
                12.2,
                32,
                FootballCardEffect.LATER_DOWNS,
            ),
            _play(
                OffensivePlayAction.TWO_MINUTE_BOMB,
                "Two-Minute Bomb",
                "A quick deep throw from the no-huddle toward the sideline.",
                12.2,
                32,
                FootballCardEffect.TWO_MINUTE,
            ),
            _play(
                OffensivePlayAction.FADE_ROUTE,
                "Fade Route",
                "A lofted throw to the back corner built for the short field.",
                12.2,
                32,
                FootballCardEffect.RED_ZONE,
            ),
            _play(
                OffensivePlayAction.HAIL_MARY,
                "Hail Mary",
                "The quarterback heaves it deep when the team needs points most.",
                12.2,
                32,
                FootballCardEffect.COMEBACK,
            ),
            # Plan step 22E: the family's average Common yards and clock again.
            _play(
                OffensivePlayAction.STAPLE_TOSS,
                "Staple Toss",
                "A go-to pitch wide that gains more each time the back gets it.",
                6.7,
                22,
                FootballCardEffect.GROWS,
            ),
            _play(
                OffensivePlayAction.STAPLE_OPTION,
                "Staple Option",
                "A favorite option read that sharpens each time the offense runs it.",
                6.8,
                22,
                FootballCardEffect.GROWS,
            ),
            _play(
                OffensivePlayAction.STAPLE_DIVE,
                "Staple Dive",
                "A bread-and-butter dive that gains more each time the line runs it.",
                6.2,
                21,
                FootballCardEffect.GROWS,
            ),
            _play(
                OffensivePlayAction.STAPLE_SCREEN,
                "Staple Screen",
                "A favorite screen whose blocking gets sharper each time it is called.",
                6.2,
                23,
                FootballCardEffect.GROWS,
            ),
            _play(
                OffensivePlayAction.STAPLE_PLAY_FAKE,
                "Staple Play Fake",
                "A trusted run fake that bites harder each time the offense shows it.",
                8.0,
                30,
                FootballCardEffect.GROWS,
            ),
            _play(
                OffensivePlayAction.STAPLE_SHOT,
                "Staple Shot",
                "A favorite deep shot whose timing gets sharper each time it is thrown.",
                12.2,
                32,
                FootballCardEffect.GROWS,
            ),
        )
    }
)

DEFENSIVE_SCHEME_CATALOG = MappingProxyType(
    {
        definition.card_id: definition
        for definition in (
            _scheme(*entry)
            for entry in (
                (
                    DefensiveSchemeAction.SHORT_PASS,
                    "Edge Force",
                    "Linebackers and corners force the Toss Run back inside.",
                ),
                (
                    DefensiveSchemeAction.NICKEL_UNDER,
                    "Nickel Force",
                    "A nickel corner fills the alley against the Toss Run.",
                ),
                (
                    DefensiveSchemeAction.TWO_MAN_UNDER,
                    "Corner Crash",
                    "Corners crash the edge to stop the Toss Run.",
                ),
                (
                    DefensiveSchemeAction.HOT_BLITZ,
                    "Hot Blitz",
                    "A fast edge pressure beats the Toss Run to the corner.",
                ),
                (
                    DefensiveSchemeAction.MEDIUM_PASS,
                    "QB Spy",
                    "Safeties and D-line shadow the quarterback to stop the Option.",
                ),
                (
                    DefensiveSchemeAction.FIRE_ZONE_BLITZ,
                    "Fire-Zone Blitz",
                    "A zone blitz squeezes the quarterback's read on the Option.",
                ),
                (
                    DefensiveSchemeAction.TWO_HIGH_PRESSURE,
                    "Alley Fill",
                    "A safety fills the alley while the D-line takes the dive on the Option.",
                ),
                (
                    DefensiveSchemeAction.THREE_DEEP_BLITZ,
                    "Three-Deep Blitz",
                    "A pressure closes the quarterback's running lane on the Option.",
                ),
                (
                    DefensiveSchemeAction.RB_RUN,
                    "Run Fit",
                    "D-line and linebackers fit the Inside Run gaps.",
                ),
                (
                    DefensiveSchemeAction.GOAL_LINE_FRONT,
                    "Goal-Line Front",
                    "A tight front against the Inside Run.",
                ),
                (
                    DefensiveSchemeAction.SPILL_FRONT,
                    "Spill Front",
                    "D-line and linebackers spill the Inside Run to the help.",
                ),
                (
                    DefensiveSchemeAction.BEAR_FRONT,
                    "Bear Front",
                    "A heavy interior front compresses the Inside Run lanes.",
                ),
                (
                    DefensiveSchemeAction.SCREEN_PASS,
                    "Screen Read",
                    "D-line and corners close down screen routes.",
                ),
                (
                    DefensiveSchemeAction.PERIMETER_CHECK,
                    "Perimeter Check",
                    "D-line and corners rally to the screen.",
                ),
                (
                    DefensiveSchemeAction.MAN_PRESS,
                    "Press Man",
                    "Corners disrupt screen releases before rallying to the catch.",
                ),
                (
                    DefensiveSchemeAction.SCREEN_BLITZ,
                    "Screen Blitz",
                    "A delayed rush closes the screen before it develops.",
                ),
                (
                    DefensiveSchemeAction.PA_PASS,
                    "Play-Action Read",
                    "Safeties and linebackers read the play fake.",
                ),
                (
                    DefensiveSchemeAction.READ_REACT,
                    "Read and React",
                    "Safeties and linebackers stay disciplined against the fake.",
                ),
                (
                    DefensiveSchemeAction.ROBBER_COVERAGE,
                    "Robber Coverage",
                    "A low safety reads the quarterback and attacks play-action windows.",
                ),
                (
                    DefensiveSchemeAction.SINKING_ZONE,
                    "Sinking Zone",
                    "Linebackers and safeties sink under routes after the fake.",
                ),
                (
                    DefensiveSchemeAction.DEEP_PASS,
                    "Deep Coverage",
                    "Safeties and corners protect the deep passing family.",
                ),
                (
                    DefensiveSchemeAction.COVER_TWO_SHELL,
                    "Cover Two Shell",
                    "Safeties and corners bracket the Deep Pass family.",
                ),
                (
                    DefensiveSchemeAction.QUARTERS_COVERAGE,
                    "Quarters Coverage",
                    "Safeties and corners protect the deep routes.",
                ),
                (
                    DefensiveSchemeAction.PREVENT_COVERAGE,
                    "Prevent Coverage",
                    "Safeties and corners protect against deep vertical routes.",
                ),
                (
                    DefensiveSchemeAction.OPENING_EDGE,
                    "Opening Edge",
                    "Linebackers and corners fly to the edge on the first snaps of the drive.",
                    FootballCardEffect.STRONG_EARLY,
                ),
                (
                    DefensiveSchemeAction.THIRD_DOWN_EDGE,
                    "Third-Down Edge",
                    "Linebackers and corners seal the edge on the late downs.",
                    FootballCardEffect.THIRD_DOWN,
                ),
                (
                    DefensiveSchemeAction.OPENING_SPY,
                    "Opening Spy",
                    "Safeties and D-line shadow the quarterback hard on the first snaps of the drive.",
                    FootballCardEffect.STRONG_EARLY,
                ),
                (
                    DefensiveSchemeAction.THIRD_DOWN_SPY,
                    "Third-Down Spy",
                    "Safeties and D-line spy the quarterback on the late downs.",
                    FootballCardEffect.THIRD_DOWN,
                ),
                (
                    DefensiveSchemeAction.OPENING_FRONT,
                    "Opening Front",
                    "D-line and linebackers attack the gaps on the first snaps of the drive.",
                    FootballCardEffect.STRONG_EARLY,
                ),
                (
                    DefensiveSchemeAction.SHORT_YARDAGE_FRONT,
                    "Short-Yardage Front",
                    "D-line and linebackers load the box on the late downs.",
                    FootballCardEffect.THIRD_DOWN,
                ),
                (
                    DefensiveSchemeAction.OPENING_SCREEN_JUMP,
                    "Opening Screen Jump",
                    "D-line and corners jump screen routes on the first snaps of the drive.",
                    FootballCardEffect.STRONG_EARLY,
                ),
                (
                    DefensiveSchemeAction.THIRD_DOWN_SCREEN_JUMP,
                    "Third-Down Jump",
                    "D-line and corners sit on the screen on the late downs.",
                    FootballCardEffect.THIRD_DOWN,
                ),
                (
                    DefensiveSchemeAction.OPENING_ROBBER,
                    "Opening Robber",
                    "A low safety jumps the play fake on the first snaps of the drive.",
                    FootballCardEffect.STRONG_EARLY,
                ),
                (
                    DefensiveSchemeAction.THIRD_DOWN_ROBBER,
                    "Third-Down Robber",
                    "A low safety robs the play fake on the late downs.",
                    FootballCardEffect.THIRD_DOWN,
                ),
                (
                    DefensiveSchemeAction.OPENING_SHELL,
                    "Opening Shell",
                    "Safeties and corners take away the deep shot on the first snaps of the drive.",
                    FootballCardEffect.STRONG_EARLY,
                ),
                (
                    DefensiveSchemeAction.THIRD_AND_LONG_SHELL,
                    "Third-and-Long Shell",
                    "Safeties and corners sink deep on the late downs.",
                    FootballCardEffect.THIRD_DOWN,
                ),
                # Plan step 22E call cycles.
                (
                    DefensiveSchemeAction.SCOUTED_EDGE,
                    "Scouted Edge",
                    "Linebackers and corners sit on a toss they have already seen this drive.",
                    FootballCardEffect.PUNISHES_REPEATS,
                ),
                (
                    DefensiveSchemeAction.SCOUTED_SPY,
                    "Scouted Spy",
                    "Safeties and D-line wait on an option read they have already seen this drive.",
                    FootballCardEffect.PUNISHES_REPEATS,
                ),
                (
                    DefensiveSchemeAction.SCOUTED_FRONT,
                    "Scouted Front",
                    "D-line and linebackers jump an inside run they have already seen this drive.",
                    FootballCardEffect.PUNISHES_REPEATS,
                ),
                (
                    DefensiveSchemeAction.SCOUTED_SCREEN,
                    "Scouted Screen",
                    "D-line and corners read a screen they have already seen this drive.",
                    FootballCardEffect.PUNISHES_REPEATS,
                ),
                (
                    DefensiveSchemeAction.SCOUTED_ROBBER,
                    "Scouted Robber",
                    "A low safety jumps a play fake the defense has already seen this drive.",
                    FootballCardEffect.PUNISHES_REPEATS,
                ),
                (
                    DefensiveSchemeAction.SCOUTED_SHELL,
                    "Scouted Shell",
                    "Safeties and corners sit on a deep shot they have already seen this drive.",
                    FootballCardEffect.PUNISHES_REPEATS,
                ),
                (
                    DefensiveSchemeAction.IRON_EDGE,
                    "Iron Edge",
                    "Linebackers and corners set the edge harder every snap they hold the chains.",
                    FootballCardEffect.STAYS_UP,
                ),
                (
                    DefensiveSchemeAction.IRON_SPY,
                    "Iron Spy",
                    "Safeties and D-line squeeze the quarterback harder every snap they hold the chains.",
                    FootballCardEffect.STAYS_UP,
                ),
                (
                    DefensiveSchemeAction.IRON_FRONT,
                    "Iron Front",
                    "D-line and linebackers dig in harder every snap they hold the chains.",
                    FootballCardEffect.STAYS_UP,
                ),
                (
                    DefensiveSchemeAction.IRON_SCREEN,
                    "Iron Screen",
                    "D-line and corners close faster every snap they hold the chains.",
                    FootballCardEffect.STAYS_UP,
                ),
                (
                    DefensiveSchemeAction.IRON_ROBBER,
                    "Iron Robber",
                    "A low safety reads the fake better every snap the defense holds the chains.",
                    FootballCardEffect.STAYS_UP,
                ),
                (
                    DefensiveSchemeAction.IRON_SHELL,
                    "Iron Shell",
                    "Safeties and corners tighten up every snap they hold the chains.",
                    FootballCardEffect.STAYS_UP,
                ),
                (
                    DefensiveSchemeAction.GRUDGE_EDGE,
                    "Grudge Edge",
                    "Linebackers and corners fly to the edge harder after every first down they allow.",
                    FootballCardEffect.FIRST_DOWNS,
                ),
                (
                    DefensiveSchemeAction.GRUDGE_SPY,
                    "Grudge Spy",
                    "Safeties and D-line chase the quarterback harder after every first down they allow.",
                    FootballCardEffect.FIRST_DOWNS,
                ),
                (
                    DefensiveSchemeAction.GRUDGE_FRONT,
                    "Grudge Front",
                    "D-line and linebackers hit harder after every first down they allow.",
                    FootballCardEffect.FIRST_DOWNS,
                ),
                (
                    DefensiveSchemeAction.GRUDGE_SCREEN,
                    "Grudge Screen",
                    "D-line and corners jump screens harder after every first down they allow.",
                    FootballCardEffect.FIRST_DOWNS,
                ),
                (
                    DefensiveSchemeAction.GRUDGE_ROBBER,
                    "Grudge Robber",
                    "A low safety gets meaner after every first down the defense allows.",
                    FootballCardEffect.FIRST_DOWNS,
                ),
                (
                    DefensiveSchemeAction.GRUDGE_SHELL,
                    "Grudge Shell",
                    "Safeties and corners play angrier after every first down they allow.",
                    FootballCardEffect.FIRST_DOWNS,
                ),
                (
                    DefensiveSchemeAction.GRIND_EDGE,
                    "Grind Edge",
                    "Linebackers and corners hit the edge hard enough to wear the ball carriers down.",
                    FootballCardEffect.TIRES,
                ),
                (
                    DefensiveSchemeAction.GRIND_SPY,
                    "Grind Spy",
                    "Safeties and D-line punish the quarterback on every snap to wear the offense down.",
                    FootballCardEffect.TIRES,
                ),
                (
                    DefensiveSchemeAction.GRIND_FRONT,
                    "Grind Front",
                    "D-line and linebackers pound every snap to wear the offense down.",
                    FootballCardEffect.TIRES,
                ),
                (
                    DefensiveSchemeAction.GRIND_SCREEN,
                    "Grind Screen",
                    "D-line and corners rally hard on every catch to wear the offense down.",
                    FootballCardEffect.TIRES,
                ),
                (
                    DefensiveSchemeAction.GRIND_ROBBER,
                    "Grind Robber",
                    "A low safety lays a hit on every snap to wear the offense down.",
                    FootballCardEffect.TIRES,
                ),
                (
                    DefensiveSchemeAction.GRIND_SHELL,
                    "Grind Shell",
                    "Safeties and corners hit every catch hard to wear the offense down.",
                    FootballCardEffect.TIRES,
                ),
            )
        )
    }
)

BONUS_CARD_CATALOG = MappingProxyType(
    {
        definition.card_id: definition
        for definition in (
            FootballBonusCardDefinition(
                FootballBonusCardAction.OFFENSIVE_DRAW,
                "Offensive Draw",
                "Draw one extra offensive card. Both teams get 1 stamina back. Once per half. Costs 10 seconds.",
            ),
            FootballBonusCardDefinition(
                FootballBonusCardAction.DEFENSIVE_DRAW,
                "Defensive Draw",
                "Draw one extra defensive scheme. Both teams get 1 stamina back. Once per half. Costs 10 seconds.",
            ),
            FootballBonusCardDefinition(
                FootballBonusCardAction.OPPONENT_DISCARD,
                "Opponent Discard",
                "The opponent discards a random defense call. Their hand stays one short until halftime. Both teams get 1 stamina back. Once per half. Costs 10 seconds.",
            ),
            FootballBonusCardDefinition(
                FootballBonusCardAction.OFFENSIVE_DRAW_DISCARD,
                "Offensive Draw & Discard",
                "Draw one extra offensive card. The opponent discards a random defense call; their hand stays one short until halftime. Both teams get 1 stamina back. Once per half. Costs 10 seconds.",
            ),
            FootballBonusCardDefinition(
                FootballBonusCardAction.DEFENSIVE_DRAW_DISCARD,
                "Defensive Draw & Discard",
                "Draw one extra defensive scheme. The opponent discards a random defense call; their hand stays one short until halftime. Both teams get 1 stamina back. Once per half. Costs 10 seconds.",
            ),
            FootballBonusCardDefinition(
                FootballBonusCardAction.CHALLENGE,
                "Challenge",
                "Undo your last offensive play, or your missed or blocked field goal or blocked punt. Both teams get 1 stamina back. Once per half. The clock is not refunded.",
            ),
            FootballBonusCardDefinition(
                FootballBonusCardAction.BREATHER,
                "Breather",
                "Your team gets 2 stamina back, the rival 1. Once per half. Costs 10 seconds.",
                offense_bars=1,
            ),
            FootballBonusCardDefinition(
                FootballBonusCardAction.WATER_BREAK,
                "Water Break",
                "Your team gets 3 stamina back, the rival 1. Once per half. Costs 10 seconds.",
                offense_bars=2,
            ),
            FootballBonusCardDefinition(
                FootballBonusCardAction.SECOND_WIND,
                "Second Wind",
                "Your team gets 4 stamina back, the rival 1. Once per half. Costs 10 seconds.",
                offense_bars=3,
            ),
        )
    }
)
# Bars every bonus card gives every player on both teams.
BONUS_CARD_TEAM_BARS = 1
ENERGY_BONUS_ACTIONS = frozenset(
    definition.action for definition in BONUS_CARD_CATALOG.values() if definition.offense_bars
)


def bonus_offense_bars(action: FootballBonusCardAction) -> int:
    """The nominal bars a bonus card gives the team that played it (+1 for every
    card, plus an energy card's own bars), before the cap."""
    return BONUS_CARD_TEAM_BARS + BONUS_CARD_CATALOG[action.value].offense_bars


STARTING_OFFENSIVE_ACTIONS = tuple(
    action
    for action in OffensivePlayAction
    if action
    in (
        OffensivePlayAction.TOSS_RUN,
        OffensivePlayAction.READ_OPTION,
        OffensivePlayAction.RB_RUN,
        OffensivePlayAction.SCREEN_PASS,
        OffensivePlayAction.PA_PASS,
        OffensivePlayAction.DEEP_PASS,
    )
)
STARTING_DEFENSIVE_ACTIONS = tuple(
    action
    for action in DefensiveSchemeAction
    if action
    in (
        DefensiveSchemeAction.SHORT_PASS,
        DefensiveSchemeAction.MEDIUM_PASS,
        DefensiveSchemeAction.RB_RUN,
        DefensiveSchemeAction.SCREEN_PASS,
        DefensiveSchemeAction.PA_PASS,
        DefensiveSchemeAction.DEEP_PASS,
    )
)


def starting_offensive_deck(prefix: str) -> tuple[FootballCardCopy, ...]:
    return tuple(
        FootballCardCopy(f"{prefix}:offense:{action.value}:1", action.value)
        for action in STARTING_OFFENSIVE_ACTIONS
    )


def starting_defensive_deck(prefix: str) -> tuple[FootballCardCopy, ...]:
    return tuple(
        FootballCardCopy(f"{prefix}:defense:{action.value}:1", action.value)
        for action in STARTING_DEFENSIVE_ACTIONS
    )
