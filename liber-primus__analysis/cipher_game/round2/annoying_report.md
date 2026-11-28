# Round 2: Mr Annoying's report

## Verdict: rejected as submitted (the cipher alone would be acceptable with complaints)

The cipher decrypts. I ran `secret/round2/decrypt.py`: 40 clauses, 604 words, 2,201 runes, 0 rune differences, and
the word and clause structure are identical. The key is public (the solved pages), and the hint names the operation,
the zero rune, the key-advance rule and the chain. Round 1 asked for LP digraph spelling, an honest doublet claim,
corrected precedents and an honest table, and most of that is done. I reject the round as submitted for two reasons:

1. **The round encrypts the wrong plaintext.** The game plaintext is `secret/plaintext.txt`. Round 2 wrote and
   encrypted a new text with sentence-length lines. Every statistic that depends on the plaintext is therefore
   measured on a text the rules do not allow.
2. **The break transposition conflicts with a target.** It cuts the visible word breaks loose from the rune stream.
   On the unsolved pages the breaks carry real structure relative to the stream (target 7). See C2.

Once the cipher is re-run on the game plaintext and the claims are fixed as listed at the end, the cipher would rate
"acceptable with complaints", but only as a rehearsal. As a model of the unsolved pages it has the problems in C2 and
C4.

## Rulings on the three questions

### 1. The plaintext swap is a rule violation

The brief fixes the plaintext. Round 2 used a different one (`secret/round2/plaintext.txt`, 40 lines). I encrypted the
game plaintext with the round-2 cipher unchanged. It round-trips exactly through `decrypt.py`, so nothing forced the
swap. The numbers on both texts:

| Statistic | Unsolved | Round-2 text (as submitted) | Game plaintext, same cipher |
|---|---|---|---|
| Clauses | 168 | 40 | 81 |
| Words per clause (mean / sd) | 17.2 / 16.3 | 15.1 / 11.4 | **7.4 / 3.7** |
| Runes per clause | 77 | 55 | **28** |
| One-word clauses | 2 | 0 | 0 |
| EA share = doublet rate | 0.66% (doublets) | 1.00% | **0.79%** |
| Short clauses (<= 31 runes) | 54 of 168 (32%) | 19 of 40 | **48 of 81 (59%)** |
| Short clauses with a prime GP sum | 33% | 2 of 19 (11%) | 8 of 48 (17%) |

Results the swap affects:

- **Target 9 (clause lengths).** It is "yes" only because the Cicada wrote sentence-length lines. On the game
  plaintext it fails as clearly as it did in round 1 (7.4 words per clause against 17.2). DESIGN.md says honestly
  that the match comes from the plaintext. The reason is that the Cicada chose a plaintext the rules do not allow.
  That makes it worse than a plaintext property: it is a parameter tuned to the target. Count it as a **miss**.
- **Target 1 rate (via the EA share).** The doublet rate is f_EA(plaintext) by construction. On the game plaintext
  it is 0.79%, closer to 0.66% than the submitted 1.00%. So the swap happened to hurt this target, but the reported
  z = +2.2 does not describe the game. The inside-word and across-gap split, and the doublet places (n = 17 now), all
  change.
- **Target 8.** The short-clause pool changes from 19 to 48, which is the test that has power. The prime share is
  17%, which is near chance (15%) and below 33%. The verdict is still a miss, now on adequate n.
- **Target 6.** Clause-final and clause-first lengths, and lag-1, depend on clause length and on the plaintext's
  word order. They must be recomputed. The lag-1 null probably survives, because the transposition kills order
  whatever the plaintext.
- **Target 5, target 3 (chi2 42 and mean GP 49.6), targets 10-12, and Part B (the round-1 attack replay).** All are
  plaintext-dependent and must be re-run. Target 3's marginal chi2 may come out differently.
- **Plaintext content.** The substitute text talks about the cipher: "YOU MAY ADD TO IT AND YOU MAY MULTIPLY IT BUT
  YOU CANNOT DIVIDE IT", "HIDDEN IN THE SPACES BETWEEN THE WORDS". This does no harm to the cipher, but it shows the
  text was written alongside the design. That is exactly why the plaintext is fixed.

DESIGN.md lists "plaintext line lengths" as hidden lever 15. Listing a lever does not make it allowed to pull it.

**Ruling:** the round must be re-encrypted from `secret/plaintext.txt` before the Solver starts. No Solver files
exist in `round2/` yet, so this costs nothing. Every self-check number must then be regenerated.

### 2. The key-sorted transposition of word lengths

**Ruling: it is a contraption tuned to two targets, and it contradicts a third. It is not a Cicada-like idea.**

- **Cicada precedent: none.** Every solved LP page shows true word breaks; they are the main crib solvers used. The
  hint line "THE WORDS ARE NOT WHERE THEY SEEM" is hintable, but nothing Cicada has done points toward fake breaks.
- **The key-sorting adds nothing.** Any per-clause shuffle of the word lengths, random or keyed, produces the same
  statistics: lag-1 near zero, clause-final length near the mean, doublets at random places in the visible words.
  The key-sort is only there to make the shuffle deterministic so that it counts as "recoverable". DESIGN.md row 9
  admits it is tuned to targets 2 and 6.
- **It does not make decryption harder.** The rune stream stays in plaintext order, so a solver reads the output as
  run-on English and never needs to invert pi. In practice the layer hides where EA falls in words and kills
  word-length order, and does nothing else. The ruling stands on that: it exists to hide two fingerprints.
- **It contradicts target 7.** The unsolved pages show 4.94% same-rune-5-apart inside words, against 3.47% across
  gaps. That is the one finding that says the visible breaks are aligned with the cipher stream. I re-cut the
  *unsolved* pages' own runes with shuffled word lengths inside each clause (20 shuffles). The in-word lag-5 rate
  fell to 3.76% +/- 0.38%, about 3 sd below the observed 4.94%. If the unsolved breaks were cut the way this design
  cuts them, target 7 would not exist. So the mechanism does not merely miss target 7, which DESIGN.md says has "no
  mechanism". It predicts that target 7 is absent.
- **The design is caught between targets 2 and 7.** A fixed-letter zero rune with true breaks would leave that
  letter's position pattern in the words, which target 2 says is not there. Fake breaks remove the pattern but also
  remove target 7. A fixed-letter model cannot satisfy both, and the transposition only picks which one to fail.
- **Window ambiguity.** The hint says "sorted by the sum". It does not say which key values are used (from the key
  index at the clause's first rune, from each word's first rune, or by rune position), nor the sort direction or tie
  rule. DESIGN.md mentions only direction and ties.

### 3. "Any per-position cipher must make doublets a single plaintext letter"

**Ruling: the identity is correct. The conclusion "must be one letter" is false.**

Under additive ciphertext autokey (c_i = c_{i-1} + y_i) over a bijection f_i, a doublet happens exactly when
y_i = 0. This happens exactly when x_i = z_i := f_i^-1(0), so P(doublet) = P(x_i = z_i). That much holds.

Nothing requires z_i to be constant. The rate is the sum over x of P(x) P(z_i = x). Only the *distribution* of z_i
needs to sit on rare letters. Using the solved LP plaintext's frequencies (LP spelling):

- If z_i is uniform over the 11 rarest letters (EO OE AE J X IA EA NG G B P), the rate is 0.60%. Over those 11 plus
  F it is 0.69%. Either brackets the target 0.66%, and the doublets then spread over about ten plaintext letters.
- Over a full-alphabet permutation of an independent English key, the minimum (rearrangement bound) is 1.21%, and
  atbash of the key letter gives 3.8% (measured 3.2-4.0% on the texts). So the Cicada's families (affine rules,
  shifts, full keys) were too narrow to find such a rule. A key restricted to a small rare-letter set is not.
- The identity needs an additive autokey outer layer. With subtractive autokey (c_i = y_i - c_{i-1}), z_i depends
  on c_{i-1}, and the doublet is not tied to any letter.

What is true, and what DESIGN.md should say: *with this outer layer, a 0.66% doublet rate requires z_i to be
concentrated on rare letters: either one rare fixed letter, or a key-selected subset of roughly 10-12 rare letters.
I found no hintable rule of the second kind.* That is a defensible judgement about hintability. It is not a theorem.
Also, the single-letter option is the one targets 2 and 7 together argue against (see ruling 2).

## Degrees of freedom

DESIGN.md says 11 structural, 2 numeric, 2 plaintext levers. I count **13 structural, 2 numeric, 3 plaintext levers**:
DESIGN.md's 15 rows, plus these three.

| # | Added row | Kind | Decryptor must guess? | Natural or tuned |
|---|---|---|---|---|
| 16 | Exact transcription of the book: which segments count as "solved", page order (Koan, Circumference, An End, Parable), digraph readings, the rune count 2,977 | structural | **yes, and fragile**: one dropped or extra rune shifts both the key alignment and every later running-sum value | natural in idea, but it rests on `lp_common.py`'s reading, which no public hint fixes |
| 17 | Key window for the transposition (key index at the clause start, against word or rune positions) | structural | yes, about 3 options | arbitrary |
| 18 | Choice of plaintext itself (the swap) | plaintext lever | no | **tuned to target 9; a rule violation** |

Search cost with the hint: sort direction and ties (4) x window (3) x c_{-1} (2) is about 24, and the run-on output
reads without any of them. The real cost is getting row 16 exactly right. The secret key is about 0 bits, so the key
size passes.

**Complexity:** a derived key (running sum), a 0-fixing multiplication, ciphertext autokey, a skip rule and a keyed
transposition. That is four to five mechanisms, against one layer for each solved LP cipher (atbash, DIVINITY
Vigenere with F skipped, the phi(p) shift). It is heavier than round 1. None of the operations has an LP precedent
except "the key waits on the skipped rune".

## Complaints, ranked by severity

**C1 (severe): wrong plaintext.** See ruling 1. Target 9 counts as a miss. Targets 1, 3, 5, 6 and 8, and Part B,
must be re-measured on the game plaintext.

**C2 (severe): the transposition conflicts with target 7 and is tuned to targets 2 and 6.** See ruling 2. The
statement "Target 7: no mechanism; I know of no hintable one" must become "this design predicts that target 7 is
absent". Shuffling the unsolved pages' own breaks removes it at about 3 sd.

**C3 (moderate): the doublet impossibility claim is overstated.** See ruling 3. Replace "any per-position bijection
... only a rare fixed letter gets near 0.66%" with the correct conditional statement.

**C4 (moderate): the key cannot cover the unsolved pages.** The book gives 2,862 key values. The unsolved pages have
12,956 runes, so the key runs out after about 22% of the text it claims to model. Any wrap or restart rule is another
parameter. A wrapped key also brings a period of about 2,862 (jittered by the EA skips). d_i / d_{i+P} would then
reduce to a plaintext ratio n_i / n_{i+P} at that period, which is detectable. DESIGN.md does not mention this. As a
model of LP, the design is incomplete. As a 600-word rehearsal, it works.

**C5 (moderate): the running sum pays for no target.** DESIGN.md says it is needed for a flat d stream. But the
primes (round 1) already gave a flat d stream, and so does any near-flat multiplier. What the running sum really
does is defeat the round-1 Solver's attack. That is a game motive, not an explanation of a finding. "Each layer pays
for one target family" is false for this layer, so mark it "anti-solver, explains nothing".

**C6 (moderate): EA = 0 is tuned to the doublet rate.** DESIGN.md admits this (row 2), which I credit. Numbering
from 1 is a genuine new convention. On solved pages, F = 0 is the natural zero. The only reason to pick EA is that
f_EA(LP English) is about 0.66%.

**C7 (minor): the results table claims more than the self-check shows.**
- Target 2 "yes": the counts are 9/4/4 (53% first, against 27% unsolved). The block z is +2.1 and n = 17. It should
  say "not rejected (weak)", not "yes".
- Target 6 "yes": the clause-first length is 3.55 against 4.44 (block z -3.6). Relative to its own mean it is fine
  (-0.09). Say that the "yes" holds only relative to the mean.
- Target 1 inside words: 1.06%, block z +2.7. That is worse than the "marginal" overall figure suggests.
- "Nothing is recovered by guessing" (Decryption section) contradicts the hint section's list of open choices (sort
  direction, ties, c_{-1}) and leaves out the window and the book transcription.

**C8 (minor): the hint is longer than any Cicada hint.** It is a five-sentence specification. It fixes most of the
choices, but by spelling out the algorithm rather than hinting at it. That is acceptable for the game, but it weighs
against "Cicada-like".

## Required changes

1. Re-encrypt from `cipher_game/secret/plaintext.txt` before the Solver starts. Regenerate `round2/ciphertext.*`,
   `decrypt_check.txt`, `selfcheck_output.txt` and the Part B replay. Delete or archive the substitute plaintext.
2. In the table, mark target 9 as a miss and report the game plaintext's clause statistics (81 clauses, 7.4 words,
   28 runes). Report target 1 at that plaintext's EA share (0.79%) and target 8 on its 48 short clauses.
3. Rewrite target 7 as contradicted by the transposition, and quote the shuffle test: the unsolved in-word lag-5
   rate falls from 4.94% to 3.76% +/- 0.38% when the word lengths are shuffled within clauses. Either drop the
   transposition and accept fails on targets 2 and 6, or keep it and list targets 2, 6 and 7 as a trade-off.
4. Replace the doublet impossibility argument with the conditional statement in ruling 3, including the
   rare-letter-set counterexample (11-12 rare letters give 0.60-0.69%).
5. State the key-exhaustion problem (2,862 values against 12,956 runes) and the rule the model would use beyond it,
   or state that the design does not apply to the full unsolved text.
6. Relabel the running sum's purpose as defeating the round-1 attack, not explaining a target.
7. Fix the hint section and the parameter table: add the transposition window and the book transcription as
   choices, and make the open-choice list consistent with "nothing is recovered by guessing". Use 13 + 2 + 3.
8. Soften targets 2 and 6 as listed in C7.
