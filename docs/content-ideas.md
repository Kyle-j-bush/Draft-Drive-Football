# New content ideas (brainstorm, 2026-12-11 and 2026-12-12)

Every new card, perk, and upgrade the user picked from the brainstorm (inspired by Magic:
The Gathering, Star Wars Unlimited, Slay the Spire, and Super Auto Pets). Not rules yet:
when one is built, its rule goes in the matching file in `docs/rules/` and its box here
is ticked. Names come later. Values are first guesses; step 23's retune sets them.

## What the user looks for

- One-line effects you understand on first read, tied to things the game already has
  (downs, the clock, the score, field position, families, habits, partners, deck makeup).
- Effects that grow or switch on over a drive, a game, or the run.
- Card "cycles": one version for each of the six families, with a set rarity.
- Replace hard-to-read player perks and flat coach upgrades. No new resources, zones,
  drawbacks, or half-long / run-long team boosts (those are today's coach upgrades).

## How hard each one is to build

- **Easy:** reads something the match already knows (down, clock, score, field
  position, energy bars, snap number in the drive, deck makeup) and changes power,
  yards, volatility, clock, or energy when the play resolves. Mostly new catalog
  entries plus the rule, the card face, and the AI's blind estimate.
- **Medium:** also needs a new count kept during a game and rebuilt from match events
  (like energy is today), changes another player's power, or changes the energy rules.
  The AI must learn to value it.
- **Hard:** lasts across the run, so it is saved (schema bump and migration), or adds a
  new kind of shop item that targets a chosen card.

Every item also needs: the AI using and buying it, the blind estimate (YDS LIVE) for
plays, the secret-defense rule for calls, stable card IDs, and tests.

## Offensive plays (one for each of the six families: 30 new cards)

### Easy
- [x] **Better on later downs** (Uncommon). Weak on 1st and 2nd down, strong on 3rd and
  4th. Built in 22D: Third-Down Toss, Short-Yardage Keeper, Fourth-Down Dive,
  Third-Down Screen, Third-Down Play Fake, Third-and-Long Shot.
- [x] **Two-minute play** (Rare). Inside the last 2:00 of a half it uses half its normal
  clock time.
- [x] **Red-zone play** (Uncommon). Inside the rival's 20 it lowers its players'
  volatility; outside it, it raises their volatility.
- [x] **Comeback play** (Rare). +1 power to its players for every point you trail by,
  with no cap (decided 2026-12-12: a team down 21 rarely comes back anyway). Built in
  22D: Comeback Sweep, Rally Option, Rally Run, Comeback Screen, Comeback Play Fake,
  Hail Mary.

### Medium
- [x] **Grows each time you run it** (Rare). +1 yard for each earlier call of this play
  this game; the count resets when it gains 0 or fewer yards. Built in 22E: Staple
  Toss, Staple Option, Staple Dive, Staple Screen, Staple Play Fake, Staple Shot.

## Defense calls (one for each of the six families stopped: 36 new cards)

### Easy
- [x] **Strong early in the drive** (Uncommon). +3 power to each
  of its players on the rival's first three snaps of the drive, normal after.
- [x] **3rd-down call** (Uncommon, like its twin "better on later downs"). +3 power to
  each of its players on 3rd and 4th down. Built in 22D: Third-Down Edge, Third-Down
  Spy, Short-Yardage Front, Third-Down Jump, Third-Down Robber, Third-and-Long Shell.

### Medium
- [x] **Punishes repeats** (Uncommon). If the rival calls the same family twice in a row,
  the second is -4 yards. Uses the habit tracking and never reveals the call. Built in
  22E as the Scouted calls (every repeat in a row is -4).
- [x] **Gets better the longer it stays up** (Rare). +1 power for each snap the rival
  doesn't score, up to a cap. Built in 22E as the Iron calls: +1 per rival snap since
  their last first down this drive, up to +5.
- [x] **Stronger when they convert** (Rare, like its twin "grows each time you run it").
  +1 power to each of its players for each rival first down, up to a cap. Built in 22E
  as the Grudge calls, with no cap.
- [x] **Tires the rival** (Very Rare). Each snap it stays up, the rival's contributing
  players lose an extra stamina bar (still never below 1 bar). Built in 22E as the
  Grind calls, with an extra ½ bar.

## Player perks (replace the hardest-to-read perks; values and base stats to tune)

### Easy
- [ ] **Strong when fresh.** At full stamina (4 bars) they get +5 power.
- [ ] **Closer.** +5 power in the last 2:00 of each half.
- [ ] **Wakes up late.** Weak in the 1st half and strong in the 2nd, or strong once the
  team trails by 8 or more.
- [ ] **Boosts whoever plays next to them.** Any play they contribute to gives the other
  contributor +5 power.

### Medium
- [ ] **Grows with every first down.** +1 power for the rest of the game each time a play
  they contribute to gets a first down, up to +5.
- [ ] **Inspires the unit.** While they have full stamina, every other player in their
  group (offense or defense) gets +2 power.
- [ ] **Helps from the sideline.** On any play this player sits out, both contributors
  get extra power (about +3). The player has lower power than others at the position,
  so plays they are in gain less. Nothing to do with partners.

### Hard
- [x] **Better with every touchdown.** +1 power each time a play they contribute to
  scores, for the whole run (saved with the roster). Built in 22G as Hot Hand on the
  Hot Hand QB (replacing Mesh Read), changed to one game only: +2 QB power for the rest
  of that game per TD the QB was in on, no cap, rebuilt from the events and never saved.
- [x] **Grows each week played.** +1 power after every game they play this run, no cap;
  they start with lower power than others at their position (saved with the roster).
  Built in 22G as Grows Each Week on the Late Bloomer (LB, replacing Green Dog), 6 below
  the other LB specialists.

## Coach upgrades (replace flat or hard-to-read ones; values and rarity to tune)

### Easy
- [x] **For when you're behind.** If you trail at halftime, your team gets +5 power in
  the 2nd half. Built in 22F: Halftime Adjustments (Uncommon; overtime too).
- [x] **Protects tired players.** Built in 22F as a 75% power floor, in two twins:
  Next Man Up (offense) and Deep Rotation (defense), both Rare.
- [x] **4th-down coach.** Going for it on 4th down gives +2 yards and costs no stamina.
  Built in 22F: Go-For-It Coach (Uncommon).
- [x] **Switches on with the deck.** Built in 22F at 6+ copies, in two twins: Identity
  Offense (6+ runs or passes, +2 yards) and Identity Defense (6+ calls stopping runs or
  passes, -2 rival yards), both Rare.

### Medium
- [x] **Rewards variety.** Built in 22F: Multiple Looks (Rare), +1 yard per family run
  this drive, up to +5.

22F removed 2 of the 18 (the user's picks, 2026-12-13): Huddle Up and Option Fit Clinic,
so with the two extra twins there are 23.

## Shop: card upgrades (last until the run ends)

### Hard
- [x] **Power upgrade** (Rare; one offensive and one defensive version). Permanently adds
  power to one chosen owned play or defense call (special cards included, never a bonus
  card). Built in 22G as one item, Power Upgrade (Rare, 3 AP), that targets any play or
  call copy: both its players +3 power.
- [x] **No-tire upgrade** (Very Rare; one offensive and one defensive version). One chosen
  owned play or defense call no longer tires its players. Built in 22G as one item,
  No-Tire Upgrade (Very Rare, 4 AP), that targets any play or call copy.

## Partners: removed first (decided 2026-12-12)

Partners are confusing and hard to follow, so they go before the new perks arrive. Today
48 of the 56 player types name a partner position, both contributing gives +10% power
(`PARTNERSHIP_BONUS`), and 19 perks only work with the partner in the play ("WITH LB").
Partners show on the draft, Depth Chart, player popup, Transfer cards, How to Play, and
the AI's draft (about 6 engine files, 11 UI files, 14 test files).

Done 2026-12-12 (plan step 22B). The 19 "WITH" perks are always-on with unchanged values:
each was already limited to the one play family the pair shared, so they fire as often as
before. 22C's ranking can replace any of them that still reads badly.

## Decisions (2026-12-12)

- Build all of this before step 23, so the retune and playtests cover it once.
- New player perks replace today's hardest-to-read perks on existing player types
  (same 56 types); the user picks which from a ranked list.
- The 5 new coach upgrades replace the 5 flattest of today's 18; the user picks which.
- All 66 new plays and calls are added; today's 60 stay as the Common base. The new ones
  fill Uncommon, Rare, and Very Rare (9 cards there today), gated by the rarity unlocks.
- The two card upgrades are sold in Plays & Schemes like Remove 1 Card: buy, then pick
  the card in the Playbook.
- Rivals use and buy everything the human can.
- 22C values (2026-12-12): wakes up late is -3 power in the 1st half and +5 in the 2nd
  half and overtime; "fresh" (strong when fresh, inspires the unit) means 3 or more
  energy bars; the sideline player has about 6 less power than the position's other
  specialists (still above Basic). The 7 replaced perks (picked 2026-12-12): Silent
  Count (QB) -> Closer; Shot Setup (QB) -> Wakes up late; Keep Read (RB) -> Grows with
  every first down; Hot Route (WR) -> Boosts whoever plays next to them; Hold the Front
  (DL) -> Strong when fresh; Bait & Jump (CB) -> Inspires the unit; Force & Fold (CB) ->
  Helps from the sideline. Runners-up for later: Pass Wall, Green Dog, Bracket, Mesh
  Read, Downhill.

## Work plan (plan steps 22A-22G in FUTURE_WORK.md, then step 23)

Each step: engine rule, card or perk text, rules file, How to Play where it teaches the
idea, the AI using and valuing it, the blind estimate for plays, the secret-defense rule
for calls, tests, and a real-window check. Values are first guesses; step 23 tunes them.

| Step | What | Size | Needs first |
|---|---|---|---|
| 22A | Bye Week waits for Finish Shop: buying it sets a locked BYE WEEK flag (header box and tracker), you keep shopping, and Finish (reading "FINISH SHOP / SKIP TO WEEK N") skips the week and shows a short BYE WEEK screen before the next shop (week 10 still goes to the playoffs). Unspent AP is lost as at kickoff; no refund | Small | - |
| 22B | Done 2026-12-12. Remove partners: the +10%, every partner line, the AI draft's partner logic; the 19 "WITH" perks became always-on with unchanged values | Large | — |
| 22C | Player perks: rank today's perks by how hard they are to read; replace the user's picks with the 7 in-game perks (strong when fresh, closer, wakes up late, boosts whoever plays next to them, grows with every first down, inspires the unit, helps from the sideline), with base stats to match | Large | 22B; user picks which perks go |
| 22D | Easy card cycles: later downs, two-minute, red-zone, comeback plays; strong early in the drive and 3rd-down calls (36 cards) | Large, repetitive | - |
| 22E | Medium card cycles: grows each time you run it; punishes repeats, stays up, stronger when they convert, tires the rival (30 cards) | Large | 22D's card plumbing |
| 22F | Done 2026-12-13. Coach upgrades: removed Huddle Up and Option Fit Clinic; added Halftime Adjustments, Go-For-It Coach, Next Man Up, Deep Rotation, Multiple Looks, Identity Offense, Identity Defense (23 in all) | Medium | — |
| 22G | Done 2026-12-13. Run-long items: Hot Hand (one game only) and Grows Each Week perks replaced Mesh Read and Green Dog; Power and No-Tire Upgrades (one item each, any play or call) in Plays & Schemes. Save format 14 | Large | — |

The formal steps (what each must deliver) are in FUTURE_WORK.md. 22A is a small
separate fix done first. 22D and 22F don't depend on each other or on 22B/22C, so they
could run in parallel sessions; 22C waits for 22B, and 22G goes last because it changes
the save format.

## Dropped (2026-12-12)

- The "game plan" card that lasts a half, and the run-long family boost: too close to
  today's coach upgrades.
- A permanent player upgrade the user can no longer remember.
