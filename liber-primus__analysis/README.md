# Liber Primus analysis scripts

Run from this folder (they read `../liber-primus__explorer/data/lp.json`).
Words and clauses follow the transcription's separators. A word gap is `-`, a
clause end is `.`, and a line break does not end a word. "Unsolved" means
`$`-segments 7–15.

- `clause_sums.py`: ciphertext GP sums of clauses, primality and divisibility
  tests, each checked against runes shuffled between clauses.
- `doublets_and_sequences.py`: doublet rates inside words and across word gaps.
  Also checks whether word sums look like random-rune sums (per-length
  probability check), whether they fall in candidate sets (primes, Fibonacci,
  the page-32 square) more than chance, and whether they follow
  Fibonacci-style recurrences mod 3301.
- `two_populations.py`: one- versus two-group mixture models (rune counts, and
  transitions inside words), compared with shuffled controls. Also checks
  whether rune frequencies and doublets vary from page to page.
- `transitions.py`: the rune-to-rune transition matrix (`transitions.json`) and
  its fit to the model "no self-transitions, otherwise proportional to rune
  frequency".
- `rune-transitions.html`: the state-machine diagram and heatmap.
- `doublet_positions.py`: where doublets fall. Checks position mod m (2–60),
  the gaps between doublets, and whether they sit at line breaks, word gaps or
  in particular segments.
- `isomorphs_autokey.py`: isomorph counts compared with shuffles that keep rune
  frequencies and the doublet shortage. Also checks the ciphertext-autokey
  difference streams c[i] − c[i−k] for k = 1–40 (IoC, periodic columns, and
  after removing prime, totient and Fibonacci streams).
- `long_isomorph.py`: the 17-rune isomorph on pages 27/67 and how often
  shuffled text produces one.
- `rune_selection.py`: rune-level chaffing. Checks the IoC of runes picked by
  position rules (mod m, primes, Fibonacci, squares, word starts and ends), and
  solved-text word sums used as positions or keys.
- `progressive_key.py`: rotor-style keys that step by a constant. Compares the unsolved ciphertext differences with plaintext differences from the published translations.
- `exponent_cipher.py`: "e seeks d". Tries exponent (c^(1/e) mod 29) and multiplier (c/e mod 29) ciphers where e comes from varying streams: previous rune, primes, word GP sums, solved-text word sums.
- `rsa_modes.py`: an RSA-style exponent permutation on single runes, chained like CBC/CFB, for every valid exponent. Gives each one's predicted doublet rate on English and the IoC of its decryption.
- `fixed_zero_layers.py`: ciphertext autokey over an inner layer that keeps 0 fixed (multiply by a key, or raise to a power). Undone with d = c[i] − c[i−1], then divide by the key or take the root.
- `rotate_vig13_autokey.py`: shift so EA becomes F, then a period-13 Vigenère that skips F, then ciphertext autokey. Checks the column IoC of the autokey-removed stream with zeros dropped, for periods 1–40.
- `pages_54_55.py`: the period-13 test on single page pairs, under all three page numberings, compared with every other page pair and with shuffles.
- `solve_p69_70.py`: solves the period-13 key on pages 69–70 (unsolved-folder images 54–55) by frequency fitting, in mod-29 and mod-28 versions, and prints the decryption.
- `pair_parity.py`: a Playfair-style pair test that tolerates skipped runes. Takes each rune (or none) as an unencrypted skip symbol and checks whether gaps between doublets are even.
- `exact_repeats.py`: exact repeated rune sequences (which the isomorph search skipped). Finds ᛞᛄᚢ·ᛒᛖᛁ (DJU BEI) on p42 and p70.
- `repeated_words.py`: where DJU BEI sits in its sections, and whether whole words or adjacent word pairs repeat more than chance.
- `crib_djubei.py`: cribs DJU BEI. Searches key-stream families (any offset, three position systems, either sign, with or without atbash) for settings that decrypt both copies to real words; lists implied keys for common 3+3 phrases; checks running keys from the solved translations.
- `crib_djubei_mul_exp.py`: DJU BEI cribs under multiplicative (c = p·k) and exponent (c = p^k mod 29) ciphers; searches for a constant key; compares GP sums of cribs with the ciphertext words.
- `convolution.py`: tries every short linear filter mod 29 (kernels up to length 4, which covers plain and recursive convolutions such as autokey) to see whether any recovers English-like text. Includes a check that it does recover a filtered English sample.
- `two_d.py`: checks for 2D structure. Measures repeat rates at every distance 1–300 in reading order, repeats between runes vertically and diagonally adjacent on the printed page (from the glyph boxes), and runes per line.
- `palindromes.py`: word-length repeats, word-length isomorphs and palindromes (compared with shuffled word order); rune palindromes and reversed isomorphs (compared with shuffles that keep the doublet shortage).
- `depth_search.py`: depth search on the autokey-removed stream. Slides every unsolved page against every other (and the whole stream against itself) at every offset, counting matches; scores the best alignments under subtraction, addition, division and XOR.
- `depth_null.py`: exact binomial p-values for the depth search, with the identical search on shuffled pages as a control.
- `running_key_stats.py`: simulates an English running key (a book) on English plaintext, mod 29 and mod 28, and compares its IoC excess with the unsolved text and the autokey-removed stream.
- `totient_mask.py`: checks whether a book key hidden under a totient or prime stream would show once the stream is subtracted. Tries offsets 0–2999, three restart schemes and both signs, on the raw and autokey-removed text.
- `sim_book_totient_swap_autokey.py`: simulates book key → totient → swap F with the least frequent rune → ciphertext autokey. Reports the doublet rate it produces and whether the totient-subtraction scan would still expose the book.
- `modern_fingerprints.py`: fingerprints of non-classical sources. Checks for byte-to-rune conversion artifacts in the step values, and human-randomness signs (repeats two or three places apart, steps to the next rune in alphabet order).
- `boundary_resets.py`: checks for cipher state resets at section, page, paragraph and line starts (first-rune distribution; repeat rate across the boundary).
- `word_position.py`: rune distribution by position in the word, and at line starts.
- `line_breaks.py`: runes at line breaks that split a word. The excess (EA, M, D…) tracks glyph width (from `glyph_widths.json`), so it comes from typesetting.
- `jpeg_forensics.py`: compares JPEG encoder settings and metadata (colour mode, quantization tables, ICC profile, appended data) for solved and unsolved pages, and decodes the data appended to `05.jpg`.
- `lp2_bytes.py`: byte-level comparison within the LP2 batch. Compares An End and Parable (73–74) with the 56 unsolved pages: header bytes, Huffman tables, how the image data ends, bits per pixel, and identity with the unsolved-folder copies.
- `apostrophes.py` (output `apostrophes.json`): finds apostrophe and quote marks in the scans, which the transcription omits. The unsolved text has 4 in-word apostrophes, contractions shaped 3+1 or 2+1 (DON'T on solved p12 confirms the convention), and 9 quote marks.
- `edit_traces.py`, `edit_gaps.py`: look for traces of post-layout edits (spacing, alignment, glyph shape, gaps between runes). Gaps are 0–8 px throughout, with no traces of edits.
- `zero_key_ciphers.py`: modern ciphers with all-zero keys, used (a) as keystream generators mod 29 or 28 on the raw and autokey-removed text, and (b) as decryption of the runes encoded as bytes. The only highlights come from IDEA and DES, whose all-zero keys are known weak keys.
- `wisdom_key.py`: uses the identical 3,368-byte `wisdom`/`folly` files from the 2013 CicadaOS disc (`2013/02/3301.iso`, `/tmp` in its boot image) as a key. Tries six rune conversions at every offset, applied cyclically or restarting each section, to the raw, autokey-removed and mod-28 text, plus hash-derived AES/ChaCha20 keystreams. Nothing scored above noise (max IoC 1.004).
- `cicadaos_pad_check.py`: reproduces the 2013 use of the CicadaOS data file `560.13` as a one-time pad (Dataset 13, offset 12821, XOR → `gbyh7znm6c7ezsmr.onion`).
- `circumference_key.py`: "shed our circumferences" / "the key is all around you" as keys. Tries the page ring as key for the interior (every start and direction), word first/last runes, and π / 2π digits (base 10 and base 29) as running keys. Nothing above noise.
- `full_model_harness.py`: runs candidate keystreams through the full model (shift a rare letter to 0, an inner layer that keeps 0 fixed, ciphertext autokey). Inner layer is a mod-28 shift or multiplication mod 29; the key advances on every rune or skips zeros; offsets and restarts are scanned. A self-test on simulated English recovers IoC 1.75 and reproduces a 0.62% doublet rate. Candidates tried: primes, totient, Fibonacci, π/2π, wisdom, zero-key AES/ChaCha20, AES keyed by SHA-256 of 19 phrases, and the page rings. All at noise.
- `word_sum_subsequences.py`: searches the word GP sums for ordered runs of consecutive terms of known sequences, with any gap or gaps of at most 50 or 20 words. Includes the page-30 square's sequence prime(F(n)+1) and its 3301-minus form. The control shuffles the word order. Best hit: Fibonacci 55, 89, 144, 233, 377 on p44–45 with gaps ≤ 50 (p = 0.002 for that test; about 0.1 after allowing for 48 tests).
- `structure_score.py`: scores peeled text by how non-random it is, using eight measures: letter and pair frequencies, column IoC for periods 2–40, repeats at distances 1–50, doublets, 5-gram repeats, compressibility. Calibrated on wrong keys. Detects a buried Vigenère layer with score 616 against 3.5 for wrong keys. Rescoring all full-model candidates with it: none exceed the control (best-of-160 for random keys reaches 5.35; best candidate 5.26).
- `retest_all.py`: reruns earlier peel tests with the structure score, each with a random-key control. Every score is saved to `results/retest_<family>.csv.gz`.
- `retest_offset0.py`: the principled subset. Wisdom conversions and the totient/prime streams starting at their beginning, either continuous or restarting per section or page, on the raw, autokey-removed and mod-28 text. Best 4.95, against random-key controls with median 4.42 and max 7.33.
- `history/`: a review of Cicada's 2012–2016 history for clues to the final layer (`history_insights.md`, written by a research agent from local copies, with sources). Includes the discovery that the first 64,167 bytes of CicadaOS `560.13` XOR `gematria-primus.jpg` give a base64 PNG of a cicada (`560_13_xor_gematria.png`), followed by "33010" filler.
- `history_hypotheses.py`, `history_hypotheses_control.py`: the history review's test ideas, run through the full model with controls. Long keys under the skip rule, pads/mp3s with "Skip" and base-29 chunking, the Valēte P.S. number, prime streams anchored at 1033/3301/1031/1229/1259 both ways, discrete-log autokey, the cicada image as a key, and periods 41–200. All at control level (best 6.97 against best-of-83 control replicates of 6.16–7.82).
- `skip_search_54_55.py`: reproduces the solvers' period-13 skip search on unsolved-folder pages 54–55 (pages 69–70 here), with controls. Without skips the period-13 column IoC is 1.379: p ≈ 0.0005 against shuffles, and the highest of 53 page pairs. Searching all pairs and periods 2–40, though, it is within chance.
- `p69_70_period13.py`: FIRFUMFERENFE and a frequency-solved period-13 key on pages 69–70, plus a per-column breakdown. No English.
- `period13_skip_model.py`: fits a period-13 key with skips by alternating best path and key estimates, on pages 68–70. Result (IoC 1.33) is within the shuffled control (max 1.35).
- `period_scan_null.py`: proper null for the period scan. Pages 69–70 at period 13 (pre-specified): z = 4.05, p = 0.0002. Searching 53 page pairs at fixed period 13: about p = 0.011. Searching all pairs and periods 2–40: z = 2.08, p = 0.055.
- `p69_70_columns.py`: per-column period-13 IoC on pages 69–70, and an odd/even contrast test. Strong columns are 2, 9, 11 and 13 (counted from the first difference). The odd/even difference is z = 0.9, not significant without skips.
- `unreasonable.py`: "do four unreasonable things each day" as irrational keys. Digits of πr/2 for 18 values of r (base 10 and 29, with and without the integer part), r per page, and the four irrationals π, e, √2, φ summed or cycled. 82 keys, all at control level (best structure 6.99 against best-of-~80 random replicates of 6.2–7.8).
- Reruns after the s+k fix (`results/rerun_add_*.txt`): nothing changes. Totient/prime with s+k scores 5.50 structure (z = 2.4 against its own best-of-160 null), chance among about 24 candidates.

## blake_wordlength_crib.py
Cipher-agnostic crib: slides every clause (>= 5 words) of Blake's *The Marriage of Heaven and Hell*
(`sources/`, the text Cicada used in 2012) along the unsolved word-length sequence, allowing EA/EO/IA/IO etc.
as one or two runes. Result: 3 hits for 5-word clauses vs 4.9 expected from shuffled word orders (p 0.77),
none for 6+ words. No sign the unsolved pages quote MHH verbatim.

## pgp_signature_key.py
The 2017-04-04 "Beware false paths" signature (`sources/pgp/`), with Cicada's key 7A35090F from keyserver.ubuntu.com.
s^e mod n is valid PKCS#1 v1.5 + SHA-512 DigestInfo, and the hash matches the clearsigned text exactly
(`'Beware false paths.  Always verify PGP signature from 7A35090F.\n\n3301\n'`): the signature is genuine and its
512 bytes are fully determined by the signing process. s is not a usable private exponent (x^(e*s) != x).
As an LP key (bytes mod 29, base-29 digits, whole packet) it scores at the random-key level.

## phrase_crib.py
Generalised word-length crib: every 4-10 word window of the solved LP text and of Cicada's signed messages
(2012-2014 archive, 2014 OutGuess messages, 2017), 2,978 windows, slid along the unsolved word lengths. Counts
match shuffled-order nulls at every k (z between -0.7 and +0.6); no match longer than 7 words. No verbatim reuse.

## base60_block_rsa.py
The base-60 block on unsolved pages 64-66: 256 pairs (alphabet 0-9A-Za-x) decode to exactly 256 bytes (max 255),
a 2048-bit number S. Tested with Cicada's two RSA-4096 keys (primary 7A35090F, subkey 671DDEB1), S big- and
little-endian: S^e mod n has no PKCS#1 or other structure (printable fraction 0.33-0.38, random is 0.37); S is
not a valid private exponent; gcd(S, n) = 1. As a modulus: small factors (2,5,43,53 / 5,14827), composite
cofactor, no close-prime Fermat factorisation, not a perfect power. As an LP key it scores at random level.
A real signature from a 4096-bit key is 4096 bits long, so a 2048-bit block cannot be one of Cicada's signatures
(chance 2^-2048); if it is a signature it is from some other, 2048-bit key.

## lp_common.py
Shared loader: every rune with page, line, column, word, clause, segment, glyph box, and the plaintext of solved
segments (workbench default ciphers and F-skips; decryption checked against the published text).

## views_calculus.py (results/views_calculus.txt)
Other "coigns of vantage" and calculus transforms, each scored with the structure battery against 40 nulls that
keep the page/line/word layout, rune frequencies and doublet rate. Views: pages rotated (read down columns, either
way), the 3D page stack (same line/column cell through all pages), acrostics (word/line/clause first and last
runes). Calculus: finite differences of order 1-3, running sums of order 1-2, formal derivative/integral over GF(29)
(c*i, c/i, i = position in page/line/word), differences and sums down columns. All 23 views at chance (best
p = 0.05 among 23) except line-first runes, which is the known typesetting effect (wide glyphs EA, M, D wrapped to
the next line when a word is split; `line_breaks.py`).

## solved_sums.py (results/solved_sums.txt)
"Book of primes": GP sums of words, clauses, lines, paragraphs, pages and sections of the solved segments, pt and
ct, vs a length-preserving shuffle null. Clause sums are prime far beyond chance in the plaintext (45 of 94, null
13.7, z 9.2); nothing at word, line, paragraph, page or section level.

## prime_clauses_channels.py (results/prime_clauses_channels.txt)
(1) The solved prime-clause effect is entirely in short (<= 31 rune) maxim-like clauses (39/59, z 11.2; long 6/35,
chance). Ciphertext of the encrypted solved sections loses it. The UNSOLVED ciphertext shows it too: short clauses
18/54 prime vs 8.3 (z 3.7, p 0.0008; robust for cutoffs 25-50 runes), not explained by parity or small factors
(18 of 22 sums coprime to 30 are prime), absent for words, lines, pages, paragraphs. Cutoff taken from the solved
pages; about six units were looked at, so treat as p ~ 0.005-0.01. One sum is 1033.
(2) Word lengths, the visible channel: English in runes (solved LP, Blake) has ~25% 2-rune words and lag-1
correlation -0.10 to -0.14; the unsolved text has 15.5% and -0.015 (shuffled 0.000 +/- 0.019). The unsolved word
breaks do not behave like English word lengths.

## prime_partitions.py (results/prime_partitions.txt)
(1) Each solved plaintext clause cut on word boundaries into consecutive all-prime pieces (fewest pieces, by
dynamic programming), with a null of the same word lengths refilled with random runes. Of 57 clauses with 6+ words,
35 can be cut (null 24.1); most of those are whole-clause primes. 22 cannot be cut at all (mostly Koan narrative
and Loss of Divinity prose), so "every phrase is prime" does not hold. (2) All 31 unsolved clauses with prime
ciphertext sums, with runes, Latin, page/lines and sum.
Word lengths: Blake spelled WITHOUT digraph runes (TH = T+H, etc.) gives 2-rune share 0.166 and 3-rune 0.230,
close to the unsolved 0.155 / 0.249; the unsolved lag-1 correlation (-0.015) is still far from English (-0.13).

## sum_preserving.py (results/sum_preserving.txt)
Tests a cipher that keeps GP sums. Word level: English reuses a few words, so for each length a few sums dominate
(2-rune words: collision rate 0.11-0.16, top-5 sums 68-71%); the unsolved ciphertext matches random runes (0.015,
14% vs 0.013, 13%), so word sums are not preserved. Clause level: a sum-preserving cipher keeps the mean GP per rune,
but English has ~45 (either spelling) and the unsolved ciphertext 51.6 +/- 0.3, so sums cannot be preserved
overall; even the 18 short prime clauses average 51.6 per rune (English expectation 45 +/- 1.9). The short clauses
are as random as the rest (unigram chi2, doublet rate).

## prime_clauses_robustness.py (results/prime_clauses_robustness.txt)
The unsolved short-clause prime excess is spread out: segments 7-11 (8/24, z 2.3) and 12-15 (10/30, z 3.1); LP1
unsolved pages 16/45 (z 3.7), LP2 unsolved pages only 9 short clauses (2/9). It holds when "short" is counted in
words (<= 5, 6 or 8 words: z 3.3-3.5). Paragraph-first short clauses are prime 6/13, others 12/41 (heading-like, small n).

## divine_keystream.py (results/divine_keystream.txt)
User's theory: prime-sum clauses are "divine", need no decryption, and are keystream for the rest. Tested: the unsolved
prime clauses (31, or the 18 short) and the solved LP prime-clause plaintext as running keys over the non-prime
clauses (3 ops, with/without F-skip, forward/reversed); each prime clause keying the clauses that follow it; the
prime sums themselves as keys (shift, multiply, decimal and base-29 digits); and the full model. Controls: keys made of
the same number of random non-prime clauses. Everything at control level (best z 1.6, p 0.07: solved LP prime
plaintext as running key). Note: the multiply control is inflated by non-prime sums divisible by 29 (key 0).

## key_bucket_test.py (results/key_bucket_test.txt)
Cipher-agnostic key test: if each key rune selects any substitution alphabet (Vigenere, Beaufort, multiplication, any
keyed 29x29 table), the ciphertext runes sharing a key rune have plaintext IoC whatever the table. Statistic: weighted
IoC within the 29 key-value buckets. Calibration with the true applied keys: Welcome 2.33 (random keys 1.18 +/- 0.09),
Koan 2 1.95 (1.13 +/- 0.14), An End 1.69 (0.90 +/- 0.5). The prime-clause keys (31 or 18 short, forward/reversed, raw or
autokey-removed, with/without F-skip) and the solved LP prime plaintext: all at control level (|z| < 2).

## passthrough_rune.py (results/passthrough_rune.txt)
Which rune passes through unencrypted? Model A: freq(X) = f_X + (1-f_X)/29; model B (encrypted runes never land on X):
freq(X) = f_X. Raw ciphertext, whole text and each section: no rune with English frequency above ~0.5% fits (F, Y, B...
strongly rejected); only the rarest (X, J, AE) are indistinguishable from "none". Autokey-removed stream: the zero
symbol (doublets) is at 0.66% +/- 0.07%, which model B fits overwhelmingly (+177 log-lik vs uniform). Runes with that
English frequency: EA 0.67% and IA 0.54% in LP spelling; in letter-by-letter spelling no rune is close (X, J 0.18%).

## ea_zero_inner.py (results/ea_zero_inner.txt)
EA rotated to 0; autokey-removed stream (86 zeros = EA, 0.66%); nonzero values tested for a periodic inner key, P 1-100,
key skipping EA or not, continuous or restarting per section. Column IoC is invariant to relabelling symbols, so the
shift and discrete-log (multiplication) domains give identical results, and the test covers ANY periodic polyalphabetic
inner layer that keeps 0 (keyed alphabets included). Best z 2.85 (P=100) vs null best-of-scan 2.93 +/- 0.51: p 0.53.
Period 13 overall z 0.97. No periodic inner key up to 100.

## ea_positions.py (results/ea_positions.txt)
If doublets mark plaintext EA (passed through under ciphertext autokey), they must sit where EA sits in words. EA in
English (LP spelling, Blake + solved LP): initial 12%, medial 84%, final 4%. Unsolved doublets: initial 27%, medial 51%,
final 22% (19 word-final vs 3.3 expected), chi2 101 vs EA but 1.9 vs a random rune position. Marking the first rune of
the pair instead is no better (23 final). No plaintext rune with a ~0.7% frequency fits; the best position-profile fit
(M) has frequency 2.4%. The doublet positions ignore word structure: the rare zero looks key/cipher-driven, not a
plaintext letter (assuming word breaks are plaintext word boundaries).

## passthrough_full.py (results/passthrough_full.txt)
Full pass-through search: every stream value v x every English rune X (relabelled pass-through allowed), model A
(rest also produces v: count n(f+(1-f)/29), position profile = mixture) and model B (rest never produces v: count n*f,
profile = X's English word-position profile); raw and autokey-removed; whole text and each section. A pair survives
if count within 2 sd and position chi2 p > 0.01. Whole text: model B 0 survivors in either stream; model A survivors
only for runes rarer than ~0.9% (AE, EO, IA, J, OE, X, EA), which add too few occurrences to show. Per section the
tests are weak: model B survivors are many and scattered (92 in seg 7, 4-5 in seg 15, the largest), always mid-frequency
letters with flat position profiles (C, M, L, H) - consistent with low power, not with a specific skip rune.

## rare_skip_positions.py (results/rare_skip_positions.txt)
Rare-rune top-level skip (form A) by word position: occurrences fitted as a mixture of the rune's English position
profile (16 classes: index from start x index from end) and random positions. Share w predicted if the rune were the
skip vs fitted w (95% CI): IA 0.145 vs 0.035 (0-0.086), J 0.050 vs 0 (0-0.029), X 0.054 vs 0 (0-0.048), EA 0.239 vs 0
(0-0.052) - all excluded. OE 0.013, AE 0.004, EO 0.003 are inside their CIs but would add only 1-6 genuine occurrences.
No rune shows its English positions (max LR 3.3, Y, over all 29). A meaningful top-level skip is ruled out.

## wordlen_sequence.py (results/wordlen_sequence.txt)
Word-length order in the unsolved text has no structure at all: lag 1-5 autocorrelations and the mutual information
between consecutive lengths equal a shuffled-order null (lag1 -0.015, z -0.7; MI z +0.1), while English (Blake, either
spelling) has lag1 -0.13 and MI 0.04-0.05 bits. English clause-final words are long (5.2-5.5 vs ~4.0 mid-clause) and
clause-initial short; the unsolved text shows neither (last 4.21, first 4.49, both at the within-clause shuffle null).
Every section agrees (lag1 -0.09..+0.11). The doublet deficit is the same inside words and across word gaps
(0.0063 vs 0.0081), so the rune cipher runs continuously over word boundaries in written order: any reordering of
words must have happened before the rune-level encryption, not after.

## clause_lengths.py (results/clause_lengths.txt)
Unsolved clause lengths (168 clauses) match English sentences: words/clause median 13, quartiles 6-25, p90 33 vs Blake
sentences 13, 7-22, 33 (KS p 0.47). Random break placement fits the bulk too (KS p 0.71) but predicts 9.7 one-word
clauses vs 2 observed (Blake-like 3.3), so the breaks look sentence-like. Consecutive clause lengths: unsolved lag1
-0.10 (shuffled sd 0.07) vs Blake +0.16 and solved LP +0.30: like word order, clause order shows no English persistence.

## unshuffle_clauses.py (results/unshuffle_clauses.txt)
Fixed (unkeyed) word rearrangements inside clauses, each undone in both directions: reverse, outside-in, half-reverse,
riffle in/out, rail fence 2-6, columnar 2-8 (33 candidates). Undoing the right one should restore English word-length
order (lag1 -0.13, i.e. z about -7.6; clause-final words ~5.5 runes, z about +6.5). Best combined z 2.9 (riffle in,
inverse), below a single random shuffle's 95th percentile (3.4): nothing restores English. Words inside clauses are not
sorted by length, GP sum, first or last rune (mean Kendall tau within +/- 0.03).

## prime_first_order.py (results/prime_first_order.txt)
Ordering words inside clauses by a plaintext property: sum/product track length (Kendall tau ~0, ruled out); prime-sum
words first/last would move odd-length words (93% of prime-sum words are odd-length) to the front/back, a position gap
of about -/+0.15; the unsolved gap is +0.007 +/- 0.011. Ruled out.

## sources/blake/ (blake_crawl.py)
Blake's works from Wikisource (122 works from the author page plus their sub-pages, 273 pages, ~276k words incl.
Songs, Marriage of Heaven and Hell, Urizen, Ahania, Los, Four Zoas, Milton, Jerusalem, letters, notebook), cleaned of
page furniture; one file per page and `_ALL.txt`. Gutenberg (maintenance), sacred-texts and the Blake Archive (bot
challenges) were unreachable.

## content_words.py (results/content_words.txt)
Codebook/word-salad test, prompted by the Some Wisdom square (SHADOWS 341, AETHEREAL 366, BUFFERS 199, VOID 130,
CARNAL 320, OBSCURA 245, FORM 91, MOBIUS 226, ANALOG 320, MOURNFUL 199, CABAL 341 fill a 5x5 square whose rows, columns
and diagonals sum to 1033). A plaintext of content words only (Blake minus function words) does NOT fit the unsolved
word lengths: 2-rune share 1% vs 15.5%, mean 5.5-5.8 vs 4.47 (chi2 5,800-11,400). Closest is all English words spelled
letter by letter (chi2 60, 9 df), with order removed for the lag-1.

## sum_to_blake.py (results/sum_to_blake.txt)
Reverse codebook (GP sum -> Blake word) applied to the unsolved ciphertext words. Note only SHADOWS, VOID, FORM,
MOURNFUL (and OBSCURA once) of the Some Wisdom square's words occur in Blake; AETHEREAL, BUFFERS, CARNAL, MOBIUS,
ANALOG, CABAL do not. Coverage of unsolved word sums by Urizen words 0.822 vs 0.821 for random runes of the same word
lengths (all Blake 0.988 vs 0.989); adjacent decoded words forming a Blake word pair: 0.020 vs 0.022 (all Blake 0.300 vs
0.302). All |z| < 1.2. The decoding reads Blake-like only because the vocabulary is Blake's.

## best_reading.py (results/best_reading.txt)
Best-reading test of the GP-sum codebook: each unsolved word replaced by the Blake (or Urizen) word with the same sum
that reads most like English (best single word by frequency; best sequence by Viterbi over a Blake word-pair model).
Real text vs 30 fake texts (same word lengths, shuffled runes): z between -0.2 and +1.0 for all four codebooks. The
unsolved ciphertext does not decode to language better than random runes through a sum codebook.

## crib_clauses.py (results/crib_clauses.txt, results/crib_clauses_top.md)
Order-free cribbing of unsolved clauses (2-10 words): every Blake line/sentence piece, solved LP clause and signed-message
sentence whose words match the clause's word lengths as a set (each word in LP spelling or letter by letter). Validation
by the running-key check: for up to 24 placements per crib, the implied key (k = s-p, p-s, s+p; s = raw ciphertext or
autokey-removed stream) scored for English-likeness with Blake rune-pair models. Control: the same cribs and search on 20
fake ciphertexts per clause. 54 clauses had cribs; 2 with p <= 0.05 (2.7 expected); Fisher combined p 0.96. No crib
reveals an English running key. Top cribs per clause are listed in results/crib_clauses_top.md.

## within_word_lags.py, lag5_followup.py (results/within_word_lags.txt, results/lag5_followup.txt)
"5-lets": runes 5 apart inside one word are equal 104/2105 = 4.94% vs 3.46% expected (z +3.7; 0 of 2000 shuffles reach
it). Lags 2-10 otherwise at chance (lag 4 z +1.8, lag 6 z -1.9); lag 5 ACROSS word gaps 3.46% (z 0.0). Present in LP1
(z 3.4) and LP2 (same rate, z 1.6), 7 of 8 sections above expectation, evenly over in-word positions; 9 words carry 2+
lag-5 matches (3.1 expected), e.g. S-D-NG-G-L-S-D-NG (p66), P-OE-J-A-NG-P-TH-P-A-NG (p51). Stronger in the raw
ciphertext (z 3.7) than after autokey removal (z 2.2). English has NO lag-5 excess (0.85x its frequency baseline) but its
absolute within-word lag-5 rate is 5.1% (LP spelling) / 5.6% (letter by letter) - what a key repeating every 5 runes
inside a word would pass through. Same index mod 5 in DIFFERENT words (adjacent, same clause, other clauses): baseline,
so any such 5-cycle key is not shared between words. Does not explain the lag-1 doublet deficit.

## lag5_search_null.py (results/lag5_search_null.txt)
Search-adjusted check: largest |z| over lags 2-30 x (inside words, across gaps, all pairs) is the within-word lag 5
itself (3.73). In 1000 shuffles keeping word lengths and the doublet deficit, the search maximum has 95th percentile 3.32,
99th 3.80: search-adjusted p = 0.014. Words with >= 3 matches at one lag (any lag >= 2): 3 real (p20 EO-D-EO-NG-EO-NG
at lag 2; p51 and p66 at lag 5) vs 1.5 expected (p 0.19), so the chunky words are not unusual on their own once any
lag is allowed; two of the three being at lag 5 is consistent with the lag-5 excess rather than extra evidence.

## dots_graphic.py (results/dots_graphic.txt)
The 5-dot graphic is one point set on three pages: page 24 (unsolved), page 40 (unsolved, exact top-bottom mirror of the
page: y24 + y40 = 3674 for every dot) and page 73 (Parable, exact left-right mirror: x24 + x73 = 2400-2401, shifted up
420 px). Same pairwise distances on all three (198, 204, 240, 318, 428, 489, 554, 583, 682, 750 px; dots 70 px wide).

## grind_period5.py (results/grind_period5.txt)
Per-word period-5 key, ground out without enumerating keys: runes j and j+5 share a key value, so for a shift cipher
p[j+5]-p[j] = c[j+5]-c[j] (Beaufort: the negative; any table: same equality pattern). Each unsolved word of 7+ runes
(559) checked against dictionary words of the same rune length (Blake corpus + solved LP, ~13.6k words, both spellings).
Words with >= 1 match: shift 209 vs fakes 206 +/- 6; Beaufort 205 vs 208 +/- 6; pattern-only 557 vs 558 (no power). No
9+ rune word matches anything. If the plaintext were English with long words mostly in this vocabulary, a true per-word
period-5 shift/Beaufort key would add hundreds of matches: that model is rejected (keyed tables, or vocabulary outside
Blake/LP, are not).

## grind_power.py (results/grind_power.txt)
Power of the period-5 grind, measured: known English encrypted with random per-word period-5 shift keys, ground with a
dictionary that excludes it. Solved LP plaintext vs Blake dictionary: 72% of its 7+ rune words covered, excess matches
0.45 per word over shuffled (91 vs 43.6 +/- 3.6). Jerusalem vs Blake-minus-Jerusalem: coverage 88%, excess 0.55 per
word. Unsolved: 0.01 per word (209 vs 206 +/- 6), at most ~0.03 at 2 sd. So a per-word period-5 shift/Beaufort key
survives only if under roughly 4-5% of the plaintext's long words are in the Blake+LP vocabulary (in either spelling),
or the spelling/alphabet differs from both tested.

## clause_composition.py (results/clause_composition.txt)
Within- vs across-clause reordering, tested on clause composition (order-free). Spread of clause mean word length
(1 = random grouping): Blake sentences 1.21-1.28 (z +7 to +9 with 2000 sentences), solved LP 0.90 (77 clauses, no
signal), unsolved 1.12 (156 clauses, z +1.1 vs random; a Blake-sized effect would be ~1.25, about z -1.2 from that):
inconclusive. Short-word dispersion is not consistent even across English spellings. Consecutive clause means: Blake +0.31
(topic persistence), solved LP +0.04, unsolved -0.03. The data cannot tell within-clause from across-clause reordering.

## reverse_repeats.py (results/reverse_repeats.txt)
Exact reversed repeats (a b c d ... later d c b a, non-overlapping), lengths 4-8, vs 300 shuffles keeping the doublet
shortage. Reversed: 114 of length 4 (null 128 +/- 11), 2 of length 5 (null 4.3), none longer - at or below chance.
Forward repeats for comparison: at chance except the known 6-rune DJU BEI. (Reversed isomorphs and palindromes were
already covered by palindromes.py.)

## prime_clause_mechanism.py (results/prime_clause_mechanism.txt)
How could short clauses be prime more often under a flat-rune cipher? Independent flat runes cannot do it; it needs
dependence within clauses. (A) No fix-up footprint: first, second, second-last and last runes are distributed alike in
prime and non-prime short clauses (permutation p 0.34-0.93). (B) Short-clause sums avoid multiples of 3 (9 vs 17.9
expected, z -2.6), not of 2, 5 or 7; long clauses are normal. (C) Prime short clauses are not unusually "deep" (share of
one-rune substitutions keeping them prime 0.300 vs 0.306). (D) Conditioned on 18 prime clauses, multiples of 3 are
still low (9 vs ~14.6, p ~0.05): weak sign of a mod-3 effect beyond the primes.

## prime_clause_mechanism2.py (results/prime_clause_mechanism2.txt)
Fix-up footprint at every position of short clauses (1st-4th, middle, last four, five relative bins): nothing (best:
middle rune p 0.11, among 14 looks). Mod-3 mix: the share of runes with value 1 mod 3 is normal in short clauses (0.468
vs 0.452 text-wide, z +1.0), in prime and non-prime ones alike, and its spread across clauses is binomial (0.85, null
0.67-1.37). Words and lines show no mod-3 avoidance. So the short-clause sums' avoidance of multiples of 3 comes from the
exact combination, not from the rune mix: it looks like a by-product of the sums themselves being steered, not of a
composition bias. Aside: prime short clauses contain only 3 U runes in 301 (10.4 expected, P 0.01), post hoc.

## fixup_power.py (results/fixup_power.txt)
Power of the fix-up footprint test: simulated short clauses tuned (just enough to reach 18 primes) by changing the last
rune. Rule "lowest rune index that makes it prime": detected 35% of the time; rule "random prime-making rune": 8%
(about the 5% false-positive rate). So the null footprint results cannot rule out a fix-up. The U shortage in prime short
clauses (3 of 301) does not recur in prime-sum words (82 vs 85.7), lines (56 vs 57.7) or long clauses (44 vs 46.3).

## nlets_by_section.py (results/nlets_by_section.txt)
Within-word same-rune lags 2-15 per section and for pages 69-70, raw and autokey-removed. Only 2 cells of ~280 reach
|z| >= 2.5 (3.5 expected by chance): no section has its own within-word period. The lag-5 excess is spread across
sections (raw z: seg 9 +2.5, 11 +2.4, 15 +1.7, 14 +1.5, 7 +1.0, 12 +0.9, 13 +0.2, 8 -0.6) rather than coming from one.
Pages 69-70 show nothing inside words (their period 13 is longer than most words).

## gp_autokey.py (results/gp_autokey.txt)
Running GP sums as keys on the real unsolved pages. Autokey in GP-value space (key = running sum, or previous rune's GP
value, of earlier ciphertext or decoded plaintext runes; restarts never/section/page/clause; plus or minus): IoC
0.999-1.001 everywhere, equal to controls. Solved-LP running GP sum as key at offsets 0-2999 (add/sub/div, raw and
autokey-removed): control level; the 1.026 for "div" on the autokey-removed stream is an artifact (dividing keeps the
stream's rare zero rare, and a near-missing symbol lifts IoC towards 29/28).

## p69_70_recipe.py (results/p69_70_recipe.txt)
The solved pages' full recipe on pages 69-70 (308 runes, period 13 after autokey removal): zero letter F or EA passing
through with the key paused; period-13 columns as shift, Beaufort/atbash-like or multiplicative, mod 29 or 28; keys
solved by hill-climbing a rune-pair English model. All 10 variants at the shuffled-control level (z -2.0 to +1.1; best
LL/rune -3.81 vs English -2.62). Every 13-rune LP/Blake word as keyword (157 words x 13 phases x 2 ops x 2 zero
letters) and totient/prime streams with the skip (24,000 settings): best results at the level expected from search size.

## cicada_periods.py (results/cicada_periods.txt)
Periodical-cicada periods: column IoC at 13, 17, 26, 34, 221 (= 13 x 17, two combined keys) and 442, raw and autokey-
removed, whole text, each section and pages 69-70, against a shuffle null of each stream (an earlier version compared
the autokey-removed stream with a 29-symbol baseline and produced spurious z at every period). Only pages 69-70 at
period 13 stands out (z +4.3, zeros kept). Period 17 nowhere; 221 nowhere beyond chance (seg 12 raw z +3.5 among ~150
cells). Whole-text scan of periods 2-400: maximum z 3.0 (period 256), the size expected from the search.

## split_shares.py (results/split_shares.txt)
Split/share theory, from aligning the two DJU BEI copies (p42/p70 = unsolved-folder 27/55, the last pages of each half
of the folder) and subtracting: the 9 runes before give G D T R U TH E B X. Extended back 40 and 120 runes the difference
is gibberish (IoC 1.115, 1.024). Every lag of the text against itself (difference and sum): no lag reaches English
(best non-trivial IoC 1.02; z maxima 4.8 and 5.3 vs ~4.3 expected from ~12,655 lags; lag 6395, the DJU BEI gap: z +1.8
and +0.6). Pairing folder page k with k+27/28/29, aligned at page start or end: IoC 0.998-1.003. A random 9-rune string
read three ways contains a 4+ rune dictionary word (Blake vocabulary) 4% of the time.

## djubei_sums.py (results/djubei_sums.txt)
GP sums around DJU BEI. DJU 129 = 3*43, BEI 159 = 3*53, together 288 = 2^5*3^2. The final paragraph of the unsolved text
is exactly pages 69-70 (308 runes, the period-13 pages) and sums to 15876 = 126^2 (perfect squares among the 15
paragraph sums: 0.07 expected). The first copy's paragraph sums to 74431 = 7^4*31; its line to 673 (prime); page 43, the
page after it, to 14161 = 119^2 (0.26 square page sums expected of 55). Lines and clauses have no excess of squares (4
vs 9.0, 0 vs 1.9). Look-elsewhere is large: many sums, many "interesting" number types.

## paragraph_squares.py (results/paragraph_squares.txt)
Perfect-square paragraph sums across the book: solved 1 of 16 (The Loss of Divinity's last paragraph, 1764 = 42^2,
unencrypted so plaintext = ciphertext; 0.15 expected), unsolved 1 of 15 (the final paragraph, pages 69-70, 15876 =
126^2; 0.07 expected). Whole book: 2 squares vs 0.22 expected, Poisson P(>= 2) = 0.02.

## gp_factor_runes.py (results/gp_factor_runes.txt)
GP sums factored into rune primes (109-smooth = every factor is a rune value). The share of rune-factorable sums matches
nearby integers for every unit (words 0.80 vs 0.75 - sums of primes lean slightly smooth - clauses 0.42 vs 0.46, lines,
pages, paragraphs and sections all within noise), in the unsolved text and in the solved plaintext and ciphertext. The
factorable paragraph and section sums read as rune multisets such as F-OE-IA, F-R-N, O-O-O-O-I, R-R-C-EA: no words.
The two square paragraphs give F-F-U-U-O-O (42^2) and F-F-U-U-U-U-O-O (126^2).

## base29_words.py (results/base29_words.txt)
Words as base-29 numbers (digits 0-28 or 1-29, either direction). Prime share of unsolved words 0.081-0.087 vs random
rune strings of the same lengths 0.087-0.089 (solved plaintext 0.073-0.093): nothing. Words equal to notable numbers
are all short (2-rune words take values below 841, so 503, 761, 126, 288, 109 turn up by chance); none is 3301 or 1033.
DJU, BEI and DJUBEI are not prime in any reading (e.g. 19663, 14829, 479575736).

## key_zero_scan.py (results/key_zero_scan.txt)
The doublet shortage under a key-side zero. An English running key ADDED under ciphertext autokey (doublet iff
p + k = r) gives at least ~2.1% doublets for every offset r, far above 0.66%: no independent-letter key does it. A key
MULTIPLIED in with one rare key rune numbered 0 (c_i = c_{i-1} + p_i * k_i, key EA = 0) gives doublets exactly where the
key text has EA: rate ~0.67% and positions unrelated to the plaintext's words, matching both facts. The 86 doublet
positions are then a fingerprint of the key text. Scan: Blake (all works and each work), solved LP plaintext and the
unsolved text itself, every offset, every rune under 1.5%: best 10 of 86 doublets on the key rune (an exact key puts all
86 there). None of these texts is the key under this model.

## key_zero_fuzzy.py, key_zero_books.py (results/key_zero_fuzzy.txt, results/key_zero_books.txt; texts in sources/books/)
Fuzzy (drift-tolerant) key-zero matching: anchor a doublet on a rare key rune, walk forward accepting the nearest rare
rune within max(2, 2% of the gap) runes. Blake (EA, IA, AE, OE, X) and solved LP: best 5-25 of 86, all equal to the
shuffled-gap controls. 'First book' / 'the Way' candidates from Wikisource - Genesis (KJV), Liber AL, the Tao Te Ching
(Legge; Giles), Agrippa's Occult Philosophy Book 1: exact best 1-10 of 86 (one P = 0.01 among ~45 tests, Tao/Legge
rune G), fuzzy EA/IA equal to controls. None is the key under the key-side-zero model with a continuous key.

## tao_keys.py (results/tao_keys.txt)
The Tao Te Ching (Legge; Giles) as a key, LP spelling and letter by letter: full model IoC 1.0015-1.0021 / structure
3.9-5.2 vs random keys 1.0020 / 4.5 (max 5.1); key-bucket test raw 1.000-1.006 and autokey-removed 1.021-1.028 vs random
0.998 / 1.025. Nothing. (A key repeating chapter 1 is excluded by the period scan to 400; the Tao also failed the
doublet fingerprint in key_zero_books.py.)

## wordlen_key_scan.py (results/wordlen_key_scan.txt)
Do the unsolved word breaks come from a key text read in order? 96 probes of 30 consecutive unsolved word lengths, each
slid along each text at every word offset; a key word matches if its rune length (LP spelling or letter by letter) equals
the unsolved word's. Best probe per text 16-18/30 against shuffled-probe controls of 16-20/30 (best-of-many-offsets
chance is ~15-16/30); no probe reaches 20. None of Blake, the solved LP, Genesis, Liber AL, the Tao (Legge, Giles) or
Agrippa Book 1 supplies the word lengths. (An English prose key would also carry English word-length rhythm, which the
unsolved breaks lack.)

### ec_pairs.py — rune pairs as elliptic-curve points over F_29
Model: the ciphertext is a stream of points (x,y) on one curve y^2 = x^3 + a x + b over F_29 (rune index = field element),
written as non-overlapping rune pairs that never cross a page. All 812 non-singular (a,b), both pairing phases, both
orders (x,y)/(y,x): 3,248 tests, on the whole unsolved text and on folder pages 40-55 (transcription 55-70).
Pass criterion: on-curve rate far above #points/841 (a real point stream would be 100% on the curve).
Result (results/ec_pairs.txt): max z 3.6 (whole text) and 4.1 (pages 40-55) against ~4.0 expected for the best of
3,248 tests; best rates 4.4% and 5.3% on curve vs 100% needed. y^2 = x^3 + 7 (secp256k1 form) at chance.

### ec_points.py — GP sums and the base-60 block as elliptic-curve points
Part 1 model: consecutive values (non-overlapping pairs, both phases) are points (x, y) on one curve
y^2 = x^3 + a x + b over F_p; exact search over all non-singular (a, b) for p in {29, 59, 61, 109, 251, 257, 937, 1033, 3301}
(word, clause and paragraph GP sums; base-60 digit pairs over F_59/F_61; block bytes over F_251/F_257).
Statistic: most points on one curve; null: y's shuffled, same search. 58 tests; lowest p 0.035 (paragraph sums mod 29,
4 of 7 pairs) - expected ~2 tests below 0.05 by chance. Nothing.
Part 2: the 256-byte block as 8 x 32-byte chunks: secp256k1/P-256 x-coordinates valid 2-5 of 8 (chance 4);
(X, Y) points on curve 0/4 for both curves and both byte orders; Curve25519 u / Ed25519 decompression at chance.

## prng_lowdoublet.py (results/prng_lowdoublet.txt)
A generator + cipher that reproduces the doublet shortage. Lemma: with any key independent of the plaintext and an
additive cipher (PRNG, periodic or running key), the doublet rate is at least min_d P(plaintext difference = d):
1.79% for Blake in LP spelling, 1.31% for the solved LP plaintext - above the 0.66% target, so a chained cipher is needed.
Construction: xorshift32 keystream with k = 0 at rate q (else uniform 1..28); c_i = c_{i-1} + (p_i - X)*k_i mod 29.
Doublets fall exactly at key zeros (random positions) and plaintext X. On 12,208 runes of Blake: 0.66% +/- 0.05%
(20 seeds), flat (chi2 23-49), mean GP ~51, F 3.4%, doublet positions spread over first/middle/last, no period
(max IoC 1.04 over periods 2-100, unsolved 1.04). Cost: plaintext at key zeros is lost (~0.55% of runes).
Variant B (key = English text in LP spelling with IA rotated to 0) gives 0.44% (IA share of that key text 0.34%).
Not reproduced by this construction: within-word lag-5 excess, short-clause prime sums, word-length order.

## rune_prng.py (results/rune_prng.txt)
Pseudo-random rune generator whose output has the unsolved doublet rate: x_i = x_{i-1} + s_i mod 29, step s_i = 0
with probability q = 0.0066 else uniform 1..28 (xorshift32 underneath). On 12,956 runes: doublets 0.66% +/- 0.05%
(20 seeds), same-rune rates at lags 2-6 at the flat 3.45% level (unsolved: 3.39-3.70%), chi2 24-35, mean GP ~51.

## prng_bugs.py (results/prng_bugs.txt)
One-bug variants of PRNG pipelines (MT19937 and Blum Blum Shub, 200k runes each) against the unsolved doublet rate
(0.66%, 95% range 0.52-0.81%), flatness and memoryless doublet positions. Correct no-repeat 0%; "if" instead of
"while" (one reroll) 0.12%; step 1 + r%29 off-by-one 3.45%; C signed modulo in the step 1.77%; no-repeat on 5-bit
values folded onto 29 runes 0.60-0.63% but not flat (chi2 ~970 at the unsolved length); no-repeat memory reset every
5 runes 0.70% but doublets all at block starts (residue p = 0). Unsolved doublets are memoryless: gaps exponential
(mean 151, sd 142, KS p 0.68), no residue structure mod 2-12 in stream, page or line (2 of 33 tests p < 0.05).
No single bug tried gives 0.66% with flat output and memoryless positions.

## lang_wordlen.py (results/lang_wordlen.txt)
Unsolved word-length profile vs other languages (Project Gutenberg texts in sources/lang/: Latin x4, German, French,
Italian, Spanish, Welsh, Finnish, Swedish, Icelandic, Esperanto; English lines dropped from bilingual books),
transliterated to runes letter by letter or in LP spelling. Closest distribution: English letter by letter (TV 0.060),
then Swedish (0.10), Icelandic and English LP spelling (0.12); Latin is far (TV 0.20-0.22, mean 5.4-5.8 runes vs 4.47).
No language has the unsolved pages' flat order: lag-1 within clauses -0.01 (German -0.01, Swedish -0.03, Latin +0.07 come
close) together with clause-final words no longer than others (unsolved -0.28; every language +0.45 to +2.3; Latin
+0.1 to +2.4 by book). No language fits the distribution and the order at once.

## ea_doublet_map.py (results/ea_doublet_map.txt)
Do the 86 unsolved doublet positions map onto LP1's EA positions? Key model: LP1 (solved pages, book order, cycled),
every non-EA rune written m times and EA once (m = 1..8), any rotation, forward or backward; also any affine stretch
s in [0.5, 8] with +/-3 tolerance. Sources: EA in the LP1 plaintext (20) and in the LP1 ciphertext (131). Every case
equals the null with the same number of EAs at random positions (T1 p 0.24-1.0; T2 23 hits vs random mean 22.4).

## clause_end_profile.py (results/clause_end_profile.txt)
Mean word length by position in clauses of >= 4 words, z vs within-clause shuffles. English (Blake, 600-clause
samples): first word short (z -8.5), last word long (+14) and rarely 1-2 runes (5-7% vs 20-28% overall, z -8.5 to -12.6).
Solved LP as written (70 clauses): last 5.39 vs 3.96 (z +5.3), last <= 2 runes 4.3% (z -4.5) - the transcription's
clause marks behave like sentence ends on the solved pages. Unsolved (145 clauses): every position at the shuffle
null (1st +0.3, 2nd +2.3, 3rd +1.1, 3rd-last +0.3, 2nd-last -0.2, last -1.0), 21.4% of last words are 1-2 runes
(18.3% overall). Present in no section. No shifted bump (a long word at 2nd-last or at a clause start).

## clause_mix.py (results/clause_mix.txt)
Per-clause mix of short (<= 3 runes) and long words, clauses >= 4 words, vs dealing the same words at random into
clauses of the same sizes. Unsolved: short-word dispersion 1.15 (z +1.4), clauses with no short word 0.7% (null 1.3%),
mean-length dispersion 1.15 (z +1.4), within-clause sd 2.11 (z -1.0). English at the same size (Blake, 145 size-matched
clauses, 5 samples): z -0.4 / -0.4 / +1.5 / -0.1 (letters). The mix is English-like, but English itself is barely
distinguishable from random dealing at this size, so the test cannot tell within-clause from across-clause reordering.

## local_organization.py (results/local_organization.txt)
Local organisation that averages out globally shows up as excess dispersion of a per-unit statistic. Tests (nulls:
within-unit shuffles, or a circular shift of the rune stream against the layout): clauses sorted by word length or
word GP sum (variance of Kendall tau z -1.4 / -1.2, no perfectly sorted clause); runes sorted inside words (z -0.4;
monotone words 3.2% vs 2.5%, p 0.04, one of ~20 tests); rune composition by section/page/paragraph/line/clause
(z -1.8 to +0.2); rune vs position in word (z -0.7); first/last rune links (z +1.0, +1.1); word-length lag-1 per
paragraph (z +0.9); per-page same-rune repeats at distance 2-40, raw and autokey-removed (best cells z 3.8 and 4.1 vs
null best 4.0; cells over z 3: 8 vs 8). Nothing. The per-page scan does not recover the known period 13 of pages 69-70
(page 70 has 76 runes; that signal needs the two pages together), so short or cross-page structure can still hide.

## rune_vs_wordlen.py (results/rune_vs_wordlen.txt)
Rune identity vs the length of its word (rune x length-class chi2; first and last runes separately; GP value vs
length). Null: circular shift of the rune stream against the word layout. Solved LP plaintext: z +13 (all runes),
+24 (first), +15 (last); solved LP ciphertext as written: z +15 / +16 / +14 (its ciphers keep the dependence).
Unsolved: z +1.0 / +0.2 / -0.3, GP vs length +1.1, mean GP 50.4-52.4 at every length. Which runes make up a word
says nothing about its length: the cipher erases the link that both the plaintext and the solved ciphers keep.

## replicate_u15_delay.py (results/replicate_u15_delay.txt)
Check of an outside report's headline claim: cipher c_i = c_(i-1) + GP(p_i) + X_i with X_i = X_(i-28) + 24 for
u mod 80 in [8, 36) in section U15 (our page 30: 9-rune heading + 1,894 runes = 1,903, matching the report's count).
On 651 claimed pairs, LLR of v = d_i - d_(i-28) - 24 under English prime differences: +23.1 (report +22.8);
z +7.1 against uniform v (report: section z +7.0); shift 24 ranks 1 of 29 shifts; z ~3 against other shifts/phases.
Replicates on our transcription. (Lag, shift and phase were found by search in the report.)

## u15_blind_search.py, u15_full_search_null.py (results/u15_blind_search.txt, u15_full_search_null.txt)
Search-adjusted significance of the U15 relation. Search: lag 1-60, shift 0-28, phase 0-79 (period 80 and zone
width 28 fixed). First half only (u < 960): winner (21, 18, 79) at LLR 10.2, inside the shuffled-search range
(mean 8.7, max 12.9 of 40); it does not carry to the second half (z +1.9) - the first half alone would not have found
the relation (the report's cell scores 6.7 there). Whole section: winner is exactly the report's (28, 24, 8) at 23.1;
best cell on 60 shuffled sections: mean 5.1, sd 2.2, max 13.2 -> empirical p < 1/61; Gumbel extrapolation ~1e-5.
Freeing the period and width would widen the search by roughly 10-100x (p ~1e-4 to 1e-3).

### u54_centre_out.py / u54_centre_out_perm.py — U54 mirror reading test
Under the outside report's U54 mirror (X_(c+k) = X_(c-k) + 12, centres u ≡ 11 mod 50; replicated here, z +5.3), each centre
gives 25 letter differences v_k = GP(p_(c+k)) − GP(p_(c-k)). A beam search (5-gram LM on Blake + solved LP, 2.64 bits/rune)
finds the best English for each reading order; the real v is compared with **shuffles of the same v within the record**,
which keeps the English-difference distribution and breaks only the order. Power = planted held-out Blake, 10% corrupted, vs its own shuffles.
`u54_centre_out.py` first run invalid (uniform-v control; beam prune returned sorted-order indices) — kept as
results/u54_centre_out_uniformnull.txt for the record only.

| reading | real combined z (5 records) | planted median z per record, % > 2 |
|---|---|---|
| A1 centre-out interleaved c, c−1, c+1, … | −0.6 | +2.8, 70% |
| B two texts, both outward | +1.5 | +0.6, 10% |
| C two texts, written order | −0.7 | −0.6, 5% |
| D two texts, both inward | −0.6 | +0.4, 25% |

Centre-out interleaved English is not supported (a true one would give combined z ≈ +6). The two-text readings have
little power at 25 pairs (a two-time pad of two independent texts is weakly constrained), so B/C/D are not excluded.
Decodes look English under every input, shuffles included; do not read them as evidence.

### u15_crib.py / u15_crib_shuffle.py / u15_crib_shuffle2.py — crib dragging the U15 delay line
In each 80-rune frame the linked runes form one continuous 56-rune run (u mod 80 = 60..79, 0..35); its second half is
tied letter-for-letter to its first (w = GP(b) − GP(a)). 23 usable runs, 644 pairs. 3,666 cribs (solved-LP words ≥2
occurrences + 4,000 commonest Blake words, ≥4 runes) dragged at every offset in either half; partner letters scored by a
5-gram LM. Residues 4, 6, 26, 27, 28 belong to no rune, so many placements are impossible outright.
- Wrong-shift null (u15_crib.py): real z +3.7/+3.5 for 4–7-rune cribs, rank 1 of 29 — but planted Blake gives the same, and
  this only re-detects the known English-difference distribution of w. Not evidence of words.
- Order-aware null (w shuffled within each run): count above threshold has no power even on planted text (v1, stopped).
  Mean score of the top-k hits does: planted z +2 to +3 (text 1) and +3 to +6 (text 2); 13 and 20 of the top 50 hits are true cribs.
- **Real U15: z −1.9 … +0.2, at or below its own shuffles on every statistic.** No sign that the linked runs hold this
  vocabulary in order. Model limits: English in LP spelling, Blake/LP vocabulary, words anywhere (separators ignored),
  delay-line relation exactly as reported (lag 28, shift 24, zone [8,36) mod 80), F not special-cased.

### abc_test.py — abc conjecture
Adjacent words / clauses / lines as (a, b, c = a + b) with GP sums; quality q = log c / log rad(abc), hit = q > 1.
Null: same units shuffled. Unsolved words: 1 hit (5 + 507 = 512 = 2^9, 507 = 3·13², q 1.046) vs 0.1 shuffled (P .14);
mean q 0.412 vs 0.410; exact a_i + a_(i+1) = a_(i+2): 7 vs 3.3 (P .07, one of 27 tests). Clauses, lines, solved cipher and
plaintext: no hits, all at shuffle level. Nothing.

### godel_numbers.py / godel_followup.py — Goedel numbers of words
G1 = prod p_k^(index+1), G2 = prod p_k^GP, PI = prod GP (anagram signature); clause numbers with word GP sums as exponents.
Full table: results/godel_words.tsv (2,928 unsolved words). 13 properties vs runes shuffled across the stream (word lengths
kept): all within chance. Largest two, rechecked with 1,000 shuffles: G1−1 prime 216 vs 201 (P .15); '3301' in G1's digits
14 vs 9.2 (P .08); both P ≈ 1 after 13 checks. Anagram pairs 134 vs 126. Clause numbers: 'mod 29 == 0' and '3301 in digits'
are frequent only because the numbers are huge / contain the base 29 — trivial. Solved control differs (English structure).

### doublet_shuffle_theory.py — "one shuffle per doublet" theory
Theory: word with an internal doublet -> its runes shuffled once; doublet between words -> clause word order shuffled once.
Simulated on uniform random runes in the exact unsolved layout (2,000 reps, both step orders):
in-word 1.75% simulated vs 0.63% observed; between words 1.85–2.10% vs 0.81% (both P < 1/2000); across clause boundaries
(untouched by the procedure) 3.5% vs 0.64% (1/157, P .03), across pages 3.4% vs 0/55 (P .16). One shuffle only halves the rate.
Side effect: clause shuffling would leave most of the English clause-end effect (Blake +1.28 -> +0.95, solved LP +1.38 -> +1.09
runes); unsolved is −0.08, ~7 sd below the prediction. Rejected as stated.

### ed448_points.py — Ed448 / Curve448 ('Goldilocks') point membership
Base point sanity check passes. 256-byte block: 1 valid RFC 8032 57-byte encoding in 200 offsets (chance ~0.8; offset 128),
aligned 56-byte y / u checks 1–3 of 4 (chance 2), (X, Y) pairs 0/2. Unsolved runes as 92-rune base-29 integers (140 chunks
per alignment): Ed448 y valid mean 70.7 / Curve448 u 70.1 vs 70 expected; best of 184 alignment x curve choices 88/140
(P .001 single, ~.27 corrected). Chance.

## repeats_gap5.py (results/repeats_gap5.txt)
Table view of the 5-lets (see within_word_lags.py above): 1,124 unsolved words of >= 5 runes, 2,073 pairs 5 apart,
102 repeats vs 71.5 expected. Bucketed: 0/1/2/3 repeats = 1033/82/7/2 words vs 1055.6/65.4/2.9/0.1 expected; per word
length and the full list of words with a repeat in the results file. (Counts differ slightly from within_word_lags.py,
104/2105, which used a different word grouping.)

## word_restart_keys.py (results/word_restart_keys.txt, results/word_restart_keys_fskip.txt)
Per-word restarting keys on the 806 unsolved words of >= 6 runes: 3,3,0,1 repeated; the page-30 square sequence
prime(F(n)+1); its 3301-minus form; the Fibonacci primes. Vigenere c-k, c+k and Beaufort k-c, with and without the
solved-page F rule. Full-word matches against 17,145 dictionary words (Blake, solved LP, Agrippa, Genesis, Liber AL, Tao;
both spellings): 0 in all 24 runs (random keys: ~0.01). Positive control: the same keys on 806 planted Blake words
recover 806/806.

## reading_order_doublets.py (results/reading_order_doublets.txt)
Which adjacencies the cipher treated as neighbours (doublet shortage marks them). Within lines 0.66%; normal line junction
(end of L -> start of L+1) 4/539 = 0.74% (expected 18.6, P 4e-5); boustrophedon pairings end/end 2.2% (P .07) and
start/start 2.6% (P .17); control start/end 3.2%; vertically stacked runes 3.48% (chance); page junctions 0/54 (P .15).
The keystream ran row by row, continuously across line breaks (and, as far as 54 pairs show, across pages); not
serpentine, not by columns. Forward vs backward cannot be told apart by doublets.

## doublet_to_5let.py (results/doublet_to_5let.txt)
Could removed doublets have become 5-lets? Simulated repair on random runes in the real layout: a doublet's second rune
replaced (prob .81) by the rune 5 back with prob a, else a uniform other rune. WORD-BLIND (any position): every +1 in-word
5-let brings ~+5 across-word 5-lets (a=.3: +16 in-word, +83 across); matching the observed +30 in-word would predict ~+150
across words vs observed −4.8 ± 19: rejected. WORD-AWARE (copy only from the same word): a ≈ .6 reproduces both (+32.8
in-word, +1.1 across) with the doublet rates unchanged. So possible only if the repair knew the word boundaries while the
doublet shortage itself is word-blind.

## five_rune_words.py (results/five_rune_words.txt)
The 318 unsolved words of exactly 5 runes vs runes shuffled across the stream (word lengths kept). Doublets inside them
7 vs 43.8 (the known shortage). Everything else at chance: rune x position chi2 z −0.3; gap 2/3/4 repeats z −0.8/+2.0/+0.9
(gap 3 = P .036, one of ~12 checks); isomorph classes ABCDB 17 vs 8.9 and ABCDA 14 vs 9.0 are the largest of ~15 patterns;
first/last runes, GP sums (prime, mod 29), clause-first/last placement, adjacency of 5-rune words: chance.
No 5-rune word occurs twice (0 extra copies). English stretches of the same size (Blake, 2,928 words, LP spelling) repeat
5-rune words 176 times on average (minimum 80 in 200 stretches); all words >= 3 runes: unsolved 16 extra copies vs Blake
~1,149 (min 951). So any scheme mapping the same plaintext word to the same ciphertext word - a key restarting on every
word with a fixed key (whatever its values), a per-word transform, a fixed codebook - is excluded for English-like plaintext.

## random_clause_breaks.py (results/random_clause_breaks.txt)
Same runes and word breaks, the 167 clause breaks moved to random word gaps (anywhere / same count per page; 1,000 layouts).
Real differs in: breaks at line ends 34 vs 11.8 (z +7; inside paragraphs 19 of 146 line-end gaps vs 7.7 expected, P 4e-4;
the solved pages do the same, 12 vs 5.6, P .01 - a layout habit of the book); one-word clauses 2 vs 9.5 (P .002; sentences
are rarely one word); second word long 4.82 vs 4.43 (P .01-.02, the known clause-position effect); clause GP sum prime 31 vs
22 (P .015-.03). Not different: clause-length spread, longest clause, consecutive-length correlation, prime rune counts,
GP sum mod 29, first/last word lengths, last word <= 2 runes, runes either side of a break.

## prime_sum_clauses.py (results/prime_sum_clauses.txt)
LP2 prime-sum clauses (31) vs composite odd-sum clauses (51); odd-only because a GP sum is odd exactly when the count of
non-F runes is odd, so primality forces parity. Label permuted within rune-count quartiles (5,000x). Prime-sum clauses are
shorter (median 25 vs 68 runes, as small numbers are more often prime); length-matched, nothing differs: words, mean and sd
of word length, first/second/last word, F share, doublets, gap-5 repeats, IoC, page, rune frequencies (all |z| <= 1.2).

## gp_gaussian_maps.py (results/gp_gaussian_maps.txt, gp_gaussian_maps.png, gp_gaussian_composite.png)
Word GP sums as intensities of 2D Gaussians at each word's pixel position (unsolved pages; words split at line ends
counted per line). A first null (sums shuffled among positions) gave Moran's I z +10.6 and composite z +37 - an artifact:
sum tracks word length, and length sets spacing (short words sit close together) and margins (split words leave short
pieces at line ends). Proper null: same words, positions and lengths, refilled with random runes from the stream (300x).
Then: Moran's I z +1.5 / −0.3 / −1.2 (sigma 0.5/1/2 line heights), centroid offset z −0.2/+0.5, composite variance z −1.9.
The composite's blue margins / red centre appear identically with random runes: layout, not content.

## five_dot_grille.py (results/five_dot_grille.txt)
The 5-dot point set (images 24/40/73) as a sliding grille in pixel space: hole 1 on every unsolved rune, the other holes
read the nearest rune; 4 orientations x 3 hole orders x 5 anchor holes (the 'listed' order equals top-to-bottom). A grille
alone cannot give English (transposition keeps the flat frequencies). Test: doublet shortage between runes consecutive in
grille order (written order 0.66%). All 60 variants: 3.30-3.62%, i.e. the 3.45% of no relation; IoC at periods 1-12 flat
(1.004-1.005). The random-grille null in the output is skewed (holes falling on the same rune read it twice; mean 10%),
so the right comparison is 3.45%. The dot grille is not the encryption order, and gives no periodic structure.

## jpeg_provenance.py (results/jpeg_provenance.txt)
JPEG headers of the 75 page images (images 00-74; the --unsolved and lp_outguessed sets are byte-identical copies).
Images 17-74 all carry the 'Artifex Software sRGB ICC Profile' (Ghostscript), JFIF 400 dpi (2400x3600 = a 6 x 9 inch
page), quality-92 tables. Colour (3-component): 17-32, 39-40, 43-44, 49-57, 66, 70-74 (35); grayscale (1-component):
33-38, 41-42, 45-48, 58-65, 67-69 (23). The grayscale luminance table is identical to the colour one (only the chroma
table is absent). 10 colour pages have no coloured pixel (18, 21, 22, 26-30, 51, 52), 7 more only ~1,000. Images 00-16
have no ICC profile and fall in three groups: 0-2 and 13 (quality 100, no dpi), 3, 8, 10-12 (quality 75, no dpi), and
4-7, 9, 14-16 (quality 92, 400 dpi, the same tables as 17-74). Batches cut across sections (e.g. segment 11 = images
32-39: 32 and 39 colour, 33-38 gray). Doublet rate colour pages 0.63% vs gray 0.71% (p .56): no difference.

## page_batch_features.py (results/page_batch_features.txt)
What separates colour- from grayscale-exported images 17-74. Coloured pixels are the red elements (section-opening
rune/title, red section-end dot mark, red list numerals, red '3299'). From image 33 on, a page is colour iff it has a red
element (exceptions: 51, 52, colour with nothing red); every grayscale page has no red element (contact-sheet check).
Images 17-32 (sections 7-10) are all colour, including 8 with nothing red (18, 21, 22, 26-30). Not by section (sections
11, 12, 13, 15 are mixed), not by graphics (gray pages carry the same border art as their colour neighbours).

## offwhite_stars.py (results/offwhite_stars.txt)
Artwork artefact, not cipher-related. Off-white (240-254) specks far from ink (>16 px, beyond JPEG ringing). Faint star
shapes in the source art: a small 4-point sparkle (values 253-254) at the same spot on images 17, 18, 19 (~(1808,793))
and on 19 at (590,2804); multi-ray starbursts (values ~240-246) around the dragonfly/tree graphics on images 41-43.
Images 25-30 show the same faint twig halo at the same positions (the tree art reused). Pages 3, 10-12 (quality 75,
textured backgrounds) are dominated by noise.

## base60_functional_graph.py (results/base60_functional_graph.txt)
Claim checked: the 256 base-60 bytes (pages 64-66), read as pointers i -> B[i], 'form a tree'. A pointer array always
has one cycle per connected component; 'tree' = one component whose cycle is a self-loop (a parent array). The block as
written: 2 components (cycles of length 11 and 2), no fixed point, 95 leaves, depth 24; reversed: 2 components (5, 4).
Random 256-byte arrays: 2 components in 21%, one in 7.8%, a rooted tree in 0.3%; leaves 94 +/- 5, depth 25 +/- 8.
In this reading the block is not a tree; the base-59 reading (no f) is: see base60_tree_base59.py.
## Which program made the artwork? (art_*.py; summary)
**Answer, added last: GIMP.** The dots of image 74 carry GIMP's own fixed Dissolve pattern (z 57; art_dissolve_proof.py, end of this file). Where
the text below calls GIMP unproven, this supersedes it.

Artwork forensics only, not cipher-related. **Best supported: the drawings on images 41-43 went through the GREYCstoration /
G'MIC anisotropic smoothing filter (CImg `blur_anisotropic`), and the crosses on 17-19 probably did too.** The usual way to
run it in 2013 was as a GIMP plug-in, but the marks do not show the host: G'MIC also runs from the command line and in Krita,
and digiKam carries the same code with the same default. Strength, by claim:
- *Strong*: the 'stars' are not brush stamps, lens flares or hand strokes. They are what a filter averaging along straight
  lines in 6 directions (12 rays, 30 degrees apart, starting at 0) leaves round a faint speck.
- *Strong among what was tested*: that filter is G'MIC `smooth`. 30 degrees is its documented default angular step.
- *Inference only*: GIMP as the host. Consistent with the free-software (Ghostscript) export, but nothing in the pixels shows it.
- *Not tested*: Photoshop, Illustrator, Paint Shop Pro, Corel (not available here). A closed filter with 6 line directions could
  leave a similar star, so these are not excluded; no public description of one was found in a brief search.
- *Good*: halos and stars come from the same process. With the real source insect as input, sharpening then G'MIC `smooth`
  gives the halo band, white gap and ray fans (art_recipe_halo.py). The earlier failures below used the ink alone as input.
- *No information*: the drawing step before the filter, and art without these marks (cicada 19, borders 57-72).
Run art_native_grid.py first; it writes native_art/ (not committed). G'MIC scripts need `gmic` (2.9.4 used).

## art_native_grid.py (results/art_native_grid.txt)
The art is raster, not vector: Ghostscript enlarged it by nearest neighbour, so steps fall on a regular grid (57-85% of the
gradient on predicted boundaries, 39-50% by chance). Resolution: mayflies 154 dpi, tree and crosses 180 dpi, cicada 200 dpi.
Averaging each cell recovers the native pixels used below. This rules out auto-trace vectors as the *placed* art for these
drawings; an earlier trace that was then rasterised cannot be excluded.

## art_star_geometry.py (results/art_star_geometry.txt)
Star of image 41 in native pixels: 12 rays at 0, 30, .. 330 degrees (+-3), arms 23 px, about 3 px wide, a flat 1 level below
white with a sharp end. Same place on 43: identical pixels; on 42: 4.8% differ (the fitted grid differs slightly). The small
mark near the crosses is too faint (1 level, partly rounded away) to characterise.

## art_line_model.py, art_halo_model.py (results/*.txt)
Generic line filter with K directions against the star: K = 6 overlaps 0.77 (intersection/union), every other K <= 0.50. Rays
round the isolated dots of the cross (image 17) also sit at multiples of 30 degrees (modulation 0.58; other spacings <= 0.23), so
it had the same kind of filtering, with arms about half as long. Tree tips (25) show no 30-degree preference (0.06). Halos: line
and difference-of-Gaussian models reach held-out r of only 0.2-0.5, and directions do not help consistently.

## art_filter_sweep.py (results/art_filter_sweep.txt)
440 G'MIC GUI filters at their defaults plus 45 sketch/charcoal runs (G'MIC, ImageMagick) on a card with a dark and a faint dot.
Only 'Smooth [Anisotropic]' gives a strong 12-fold star (faint dot: 12-fold share 0.60, 1 level deep). Limits: only 242 of the
440 gave a usable same-size image (the menu list is newer than the 2.9.4 binary; some need other input), and defaults only.

## art_greycstoration_match.py, art_star_figure.py (results/art_greycstoration_match.txt, results/art_star_match.png)
Real G'MIC output against the star. A 3x3 dot, amplitude 60 (default), step 30 (default) and edge protection turned down (0.1,
anisotropy ~0) overlaps 0.83, differing mostly by single edge pixels. Refitting at other steps (15-90 degrees) gives at most
0.49. With default edge protection (0.7) the overlap is only 0.18, so either the settings were changed or a G'MIC effect
that calls the filter this way was used. (G'MIC 'Pencil' is not it: it leaves no star on a test dot.)

## art_gimp_sparkle_match.py (results/art_gimp_sparkle_match.txt)
Rival: GIMP's Sparkle with 'Inverse' and 6 points also gives 12 rays, overlap up to 0.61 with a freely chosen threshold, but
its rays are 48-255 levels deep against 1. Less good; possible only if blended at very low opacity. Other GIMP filters tried
(photocopy, cartoon, softglow, oilify, neon, DoG, unsharp, motion blur) give no star. GIMPressionist and stock star brushes
were not compared numerically.

## art_greycstoration_halo.py (results/art_greycstoration_halo.txt)
Negative. G'MIC smooth (120 random settings), and smooth then unsharp (80), run on the solid ink alone: the best fits reach
held-out r of 0.01-0.29, no better than simpler models, and 30 degrees is not preferred. The input drawing is unknown, so
this does not count against the filter, but the halos do not support it either.

## art_star_depth.py (results/art_star_depth.txt)
Correction to art_greycstoration_match.py, which scored the outline only. Its best fit (3x3 speck 60 levels dark, output rounded)
has a centre 9 levels deep; the real star is 1 level deep throughout. A 3x3 speck only 1 level below white (254), with the
output truncated to 8 bits instead of rounded, gives 1 level from centre to tip: overlap 0.77, 92.6% identical pixels, still at
amplitude 60 and step 30. This is the better account. Truncation is assumed, not shown. Full default settings still fail (0.18).

## art_filter_inverse.py (results/art_filter_inverse.txt)
Stars and halos: one process? For: the mayfly halo band is densest 12-20 px from the ink and falls off from about 21-23 px,
the length of a star arm (23 px); the tree band ends at about 13 px, where the rays round the cross dots end too (same 180 dpi).
Against a *single* pass: the star settings applied to the ink alone overlap the faint zone by only 0.47 (mayfly), 0.40 (tree)
and 0.06 (cross) at best, no better than 22.5 degrees, and give no white gap. Undoing the filter by residual correction works
on a known drawing (error 19.7 -> 3.3) but does not reduce the misfit on the mayfly at all (4.86 -> 4.86; at 45 degrees
4.67 -> 4.61). So the art is not the direct output of this filter at the star settings: another setting or a further step
(sharpening or lifting whites would leave the gap) is missing. That missing step is a hypothesis, not a finding.

## Source of the mayfly (art_mayfly_register.py, art_star_on_plate.py; results/*.txt)
The insect of images 41-43 (called 'dragonfly' in earlier commits and still in the native_art names) is mayfly no. 5 of a printed
plate on metafysica.nl (523x755 px copy supplied by hand; third-party image, not committed: pass its path as argv[1]). Mirrored,
no rotation, scale 1.02: fine correlation 0.88, best other insect 0.75. A near-1:1 scale suggests this web copy was used. The page
art is the insect plus its 180-degree turned copy. The isolated star falls on blank paper 6 px from the ink of the neighbouring
mayfly 7, so 'crumb left by the eraser' is possible but not confirmed.

## art_source_sweep.py, art_gmic_defaults.py, art_recipe_search.py, art_recipe_refine.py (results/*.txt)
From the real source: no single G'MIC filter at defaults reproduces the art (best r 0.87, untouched source 0.83); smoothing filters
lead on the faint areas. Among multi-step recipes, sharpen > smooth > contrast scores best on ink (held-out 0.89, Gaussian blur
0.885), a small margin, and there the angular step does not matter (15-60 degrees all 0.89).

## art_recipe_halo.py (results/art_recipe_halo.txt, results/art_halo_match.png)
Scored only on faint marks over the source's blank paper (left half fits, right half tests). Sharpen (radius 1, x8) then G'MIC
smooth (53, 0.5, 0.3, 2.3, 2.0; step 30) gives halo, gap, bands beside the tails and fans at the leg tips; held-out rank
correlation 0.56. Not settled: smoothing alone reaches 0.51-0.53, another order 0.57-0.59, and this score does not single out
30 degrees (36: 0.59). The recipe leaves the wings solid where the page shows texture, so it is not the complete recipe.

## art_recipe_angle.py (results/art_recipe_angle.txt)
Ray fans at the four leg tips, recipe fixed, only the angular step varied: 30 degrees matches best (0.65; next 22.5 at 0.58, others
0.47-0.53). Independent of the star fit, but a modest margin, and one of the four tips prefers other steps.

## art_reverse.py, art_reverse_learn.py, art_reverse_stage.py (results/*.txt, results/art_reverse.png)
Can the filtering be undone? Not usefully with what is known. Scored against the real source insect (page art as is: r 0.80, fine
detail 0.66). Residual correction with three recipes explains the page better each step (forward misfit 3.5 -> 2.1, 3.4 -> 1.2,
1.8 -> 0.9) but ends no closer to the source (0.74-0.79, detail 0.54-0.62). A learned inverse (trained on one half, tested on the
other) gets 0.77; on the wings 0.64 against 0.62 for a plain tone curve, gain +0.018 (95% -0.014 to +0.049), not significant; its
mean error (15.7 levels) is about that of the tone curve (15.7 vs 16.1; page 22.1). The undone image is not closer to a
contrast-boosted source than the page itself is either. The star does not collapse to a speck: truncation to 1 level removed its
strength. Residual-correction runs at step 0.7 hit the time limit and are missing. Figure: page, undone (halo recipe),
learned, source.

## art_informative.py (results/art_informative.txt, results/art_informative_rays.txt)
Tests restricted to page pixels that are neither near-black nor flattened to <= 2 levels (mask from the page alone, 7,348 px).
Undoing the filter still fails there: fine detail 0.67 as is, 0.56-0.59 undone or learned (all drops significant). Forward recipes: those
pixels are mostly ink, and contrast + plain blur does as well as G'MIC smoothing (0.82). On the star process alone (blank paper
in the source, page 3+ levels, not flattened; 7,179 px) the best G'MIC recipes beat Gaussian ones (test 0.41-0.50 against <= 0.36), but
these short searches are noisy and do not identify the angle (36 degrees has the single best score, 0.50).

## art_ray_directions.py (results/art_ray_directions.txt)
Direction of every faint thin ray over that blank paper, measured without fitting a recipe. The page has peaks at 0, 30, 60, 90, 120
and 150 degrees; locking to 30 degrees +0.16 (95% +0.14 to +0.19). The source run through G'MIC at known steps calibrates this:
a 30-degree step matches the page histogram best for two of three recipes (r 0.97; 99% and 92% of block-bootstrap samples), 60
degrees for the third (0.97 against 0.95), but a 60-degree step cannot give the page's peaks at 30 and 150. 22.5, 36 and 45 fit
worse. Limits: the 0/90 peaks partly come from the pixel grid; this shows the 12 directions, not which product used them.

## art_oak.py, art_oak_blur.py (results/art_oak.txt, results/art_oak_blur.txt, results/art_oak.png)
The oak of images 49 (soft) and 72 (outline) is not the tall 'tree' of images 25-30 used in the sections above. Its origin is the photo
https://commons.wikimedia.org/wiki/File:DeadTree.jpg (R Neil Marshman, CC BY-SA 3.0, uploaded 2005; its silhouette appears in the figure),
mirrored, not rotated: correlation at 5 px blur 0.88 (72) and 0.92 (49), against 0.63-0.77 for the unmirrored or upside-down photo,
and the limbs coincide in the overlay. The outline lacks the fine twigs and has a flat-cut foot, so a simplified silhouette came in between;
whether Cicada made it or took it from clip art is not decided. The trunk mask below the horizon was drawn by hand.
Both are embedded at 72 dpi (mayflies 154, tall tree and crosses 180), so they came by another route. *No star process in either*: 49 has the
spectrum of a plain Gaussian blur, sigma 4.6 native px (linear fit R2 0.99; Gaussian controls 0.999, G'MIC controls <= 0.70; assumes
the 72 silhouette as the unblurred drawing), and the faint marks on 72 end 3 px from its lines, without halo or rays.

## art_oak_outline.py, art_oak_brush.py, art_oak_kernel.py, art_oak_figure.py (results/art_oak_{outline,brush,kernel}.txt, art_oak_outline.png)
Remaking the oak to learn about the toolset. *Outline (72)*: never darker than 64 levels = 25 % grey, also where lines crowd, so a full-strength
line was lowered to 25 % (opacity or colour); straight runs read 18 64 18. The enclosed trunk was filled and outlined again by about 170
method/setting combinations. Edge filters (GIMP, Find-Edges-style Sobel formula, G'MIC) and GIMP's plain selection stroke give two equal
pixels or a bare one-pixel line (error 4.7-8 levels); blurred ImageMagick EdgeOut 3.3 but too pale. Closest is a one-pixel path with a small
round tip: ideal blurred line 2.6, GIMP hard round brush 2 px 3.0, 2.5 px 3.8 with section 17 64 17. The path was derived from the page
itself, which favours this family; the edge filters got the same filled shape. Photoshop's brush, stroke and Find Edges themselves were not run.
*Blur (49)*: trunk sections fit a true Gaussian to 0.4 levels rms on four of five rows (rounding alone gives 0.3); ImageMagick 0.6 and a
GIMP 2.8 RLE blur re-created from memory 0.5 fit too. Three box blurs (0.8), GIMP 2.10 (1.3), linear-light (1.6) and G'MIC 2.9.4 (2.4)
fit worse. Sigma 4.6 (spectrum) to 5.2 (trunk, assumes a hard-edged bar). Halo is cut flush on the left, so the blur stopped at a border.
Reading: ordinary raster-editor work (select, stroke or draw, 25 %, Gaussian blur). It fits GIMP 2.8 and probably Photoshop, and does not
separate them.

## Real GIMP 2.8.10 + G'MIC 1.5.7.1 of 2014 (art_gimp28_*.py, gimp28_*.sh; results/art_gimp28_*.txt, results/*_gmic157.txt)
Set-up: the 289 Ubuntu 14.04 packages of gimp, gimp-gmic and gmic (checked against Ubuntu's signed index), unpacked to $SCRATCH/g28 and run
without installing: gimp28_wrapper.sh = $SCRATCH/g28.sh, gimp28_gmic_shim.sh = 'gmic' on PATH for rerunning older scripts. Libraries are linked
in $SCRATCH/libs28 without the C library, for which the host's is used.
- *Star* (art_gimp28_star.py, results/art_gimp28_star.png): a 3x3 speck 1-4 levels dark, passed through plug-in-gmic inside GIMP 2.8
  (amplitude 60, sharpness 0.1, anisotropy 0.3, rest at menu defaults, 30 degree step), gives the star of image 41 with overlap 0.88, 96.5 % of
  pixels identical, 1 level deep like the page. Sharpness 0.1 is an artefact of testing the star alone (menu default 0.7 then gives <= 0.26): see art_star_context.py below. The plug-in truncates to
  8 bit itself; truncation was an assumption before. Other angular steps <= 0.48 (at anisotropy 0.001, where 30 gives 0.77).
- *Fit* (art_gimp28_star_fit.py): best sharpness 0.08-0.16, amplitude 56-64, speck 3x3. Freeing all settings on half of the star gives
  96.6-97.0 % on the other half. The climb started at the defaults, so its staying there is weak evidence. About 80 of 2569 pixels still
  differ, mostly at ray tips. The second star lies in the halo and cannot be used as a test.
- *Ray directions* with G'MIC 1.5.7.1 (art_ray_directions_gmic157.txt): as before; 30 degrees wins in 99 % of resamples for two recipes, the
  third again prefers 60.
- *Blur of 49* (art_gimp28_blur.py): GIMP 2.8 fits like an exact Gaussian (0.4-0.7 levels rms; exact 0.4); radius 16 as set: 0.7 (IIR).
- *Outline of 72* (art_gimp28_outline.py): small round brush along a pixel path 2.8 (r 0.945), section 16 64 16 at radius 0.7-0.8 hard; stroke
  on the selection edge 4.5, edge filters 6.9 or worse. No exact match. Scripted GIMP 2.8 ignores brush size, so brushes were generated at size.
Limits: digiKam/GREYCstoration share the algorithm and were not run; Photoshop was not run, but has no built-in filter known to do this.

## Mayfly remade in the 2014 set-up (art_star_context.py, art_mayfly28*.py; results of the same names)
- *Context matters* (art_star_context.py): G'MIC scales its edge measure to the strongest edge in the picture. With an insect (or a black block) in
  the same image, pure menu defaults (60, 0.7, 0.3, 0.6, 1.1, 0.8, 30) give the star: overlap 0.77 for a speck 1-2 levels dark, 0.82 at 4, up to
  0.88 at 7-10 (centre then 3-5 levels, page 1). Other angular steps <= 0.49. No slider has to be changed for the star.
- *What came before the smoothing* (art_mayfly28.py; fit left half, test right): with defaults locked, contrast boost (white cut + gain), then a
  slight blur (sigma about 1.1 px), then G'MIC wins in all four runs: test 0.66, insect r 0.91. Without the smoothing 0.56, Gaussian instead 0.56.
- *Do the defaults fit?* (art_mayfly28_check.py): changed singly, amplitude peaks at 60-80, sharpness 0.7-1.2, anisotropy 0.3-0.5. Tensor smoothness
  does not: 2-2.5 beats the default 1.1 clearly, and brings the detached halo and its white gap (art_mayfly28_sigma.py). The star fits 0.6-6 alike.
- *Final recipe* (art_mayfly28_final.py, results/art_mayfly28.png): contrast boost > blur 0.9-1.1 > G'MIC smooth with tensor smoothness 2.1-2.3,
  rest default. Same order wins in four random starts; test 0.78 (insect 0.92-0.93, detail 0.81-0.84, blank paper 0.56-0.60, was 0.28).
  Sharpening is not needed; this replaces the sharpen > smooth recipe above. A second smoothing or a contrast step afterwards does not help.
- *Still off*: halo too common (0.68-0.79 of the paper marked, page 0.49), page has more fine rays and broken wing lines. JPEG specks in
  the source could seed them; not tested. Contrast settings trade off and are not pinned down. The mayfly score hardly separates angles.

## GIMP identified: image 74 (art_dots74.py, art_dots74_check.py, art_dissolve_*.py; results of the same names)
- Image 74 is the filtered mayfly of image 41 as single-pixel dots on a 96 dpi grid, about one dot cell per native pixel of 41. The chance of a dot
  equals darkness/255 of image 41 from 0.4 % to about 50 %, including the invisible halo (paper blank in the plate: 64 dots on the halo, 5 off it).
  Image 41 predicts the dots better than the plate does (log-likelihood gain 3124 against 2532). So 74 was made after the filtering, by a random dissolve
  (neighbouring dots uncorrelated; error diffusion would give -0.16).
- GIMP's Dissolve mode seeds its random numbers with constants, so its pattern is the same for every user and depends on pixel position only.
  Rendered in real GIMP 2.8.10 it matches the dots at one offset, 1 row and 2 columns from the image origin, not mirrored or turned: z 57.3, runner-up
  5.3, 3.2 million offsets. 13 of 13 blocks away from the top edge match separately at that offset (z 16-28); random dots and a row-shuffled map
  give about 5. From the art of image 41 plus GIMP's pattern, 90 % of predicted dots are on the page and 86 % of its dots are predicted (map
  moved by a few pixels: 46 % and 44 %). results/art_dissolve.png: page left, prediction right.
- art_dissolve_gimp.py first reported *no* match: it searched offsets from 0 up and the row offset is -1. Kept for the record.
- Superseded below: the 90 %/86 % came from a fitted alignment; with exact pixels it is 99 % both ways.
- Limits: GIMP 2.10 has 99.6 % the same pattern, so this does not date the version; forks of GIMP share it too. It shows GIMP was used on the
  already filtered mayfly, not directly that the G'MIC step ran inside GIMP. The solid body has fewer dots than predicted (0.77).

## What seeds the extra rays? (art_specks.py, art_ray_centres.py, art_reachable.py, art_reverse28.py)
JPEG specks do not: the page is no darker at their positions (0.83 against 0.88), and specks put in wrong places improve the fit equally. The rays
start at leg sides and line ends (nearer to ends than random, p 0.013), which hints at a rough-edged filter input; not confirmed. art_reachable.py
(can any input give the page at a given angle?) cannot tell angles apart even on a known remake and is not evidence. Reversal with the final recipe
recovers the input of the remake almost fully (r 0.998 detail) but still not the page's source (detail 0.71 -> 0.65): the recipe, not the method, is the limit.

## gimp_dissolve_check.py (results/gimp_dissolve_check.txt)
The simplest form of the GIMP proof, also printed on the public report. A black layer at 50 % Dissolve is exported from GIMP (400x400, layer at the
origin); dots of image 74 in sparse areas must then lie on black pixels. 936 dots: 99.6 % (GIMP 2.8.10) and 99.7 % (2.10.36) do; with the pattern
moved, even by one pixel, 48-54 %.

## Exact pixels: image 41 -> image 74 at 99 % (art_dissolve_map.py, art_dissolve_exact.py, art_body_strip.py)
art_dissolve_map.py gets GIMP's threshold for every pixel (all 256 levels, real GIMP 2.8.10). Images 41 and 74 share the same pixel grid: cell (r,c) of 74 is native
pixel (r+12, c-15) of 41, 42 and 43. With only that shift, outside the body 99.1 % of the page's dots are predicted (10 missed of 1112) and 98.8 % of
predicted dots are on the page (14 extra). Most misses are within a few levels of the threshold (JPEG); a few are 10-30 levels off. In the body all 642
dots are predicted but 115 extra ones too: a strip that is light in 74, and in the plate, is filled in dark in 41-43. So 41-43 were retouched there, and
earlier recipe scores counted the correct highlight as an error.

## Plate -> image 41: still about 80 % (one entry per script; error = mean absolute sqrt-darkness difference, lower is better)
- art_plate_same_scan.py: left-over shifts of 1-2 px looked like a different scan; the control (remake from the plate) shows the same shifts. Rejected.
- art_recipe74.py: refit with the retouched body left out; no better (about 0.80 of dots, 0.71 of predictions).
- art_prefilter_make.py, art_prefilter.py: 64 inputs (plate + GIMP 2.8 filters: cartoon, photocopy, unsharp, erode, oilify, ...) before the recipe. None closes the
  gap (best 0.771 against 0.762 without). Done on the old bent alignment and with 40 runs each, so weak as a rejection.
- art_native_plate.py, art_recipe_joint.py, art_exact_pixels.py: the bent, resampled input was hurting the fit. Untouched plate pixels, mirrored, at whole-pixel
  offset (111,141) score 0.783 against 0.750/0.758 half a pixel off. Scale 0.997-1.003 and 0.1 deg rotation cannot be told apart.
- art_residual.py: the fine speckle missing from the remake matches the plate's own detail at exactly zero shift (r 0.246, controls 0.024).
  This supports use without resizing, and says some sharp detail survived the blur.
- art_order_exact.py, art_smooth_params.py, art_blend.py, art_two_layers.py: contrast before blur is clearly needed (error 1.25 against 1.6 and up). Blend modes, sharp-over-blurred
  layers, other interpolation, iterations and free filter controls gain little (best test error 1.155-1.21). Best dot scores about 0.78-0.81 and 0.79-0.85.
- art_ceiling.py: trees trained on one half of the insect, with no recipe, reach 0.77/0.86 on the other half: the same ceiling. On a remake with a known recipe the
  same learner reaches r 0.990 (page 0.934), though only 0.78 on fine detail, so it is a rough guide, not a proof that nothing is left to find.

## GIMP filters after the contrast step, exact pixels (art_prefilter2_make.py, art_prefilter2.py; results art_prefilter2_scores.txt)
122 of 128 inputs scored, 24 runs each. Best cartoon radius 3: test error 1.198 against 1.265 without a filter; no better than recipes already found (1.155-1.21).
Missing step not found. Not scored: A_retinex, A_unsharp_5_2, B_dilate1, B_photocopy_r20_s0.5_b0.2_w0.2, B_retinex, B_unsharp_5_2.

## Signposts, images 17-19 and 39
- art_signposts.py: the four posts compared on 17 and 19 are one drawing, repeated and turned (r 0.996). 39 is a different drawing, so there is no second copy to combine.
  About 9 % of pixels in the box on 17 still carry tone (mayfly 26 %); the inside of the post is clipped to black.
- art_signpost_ring.py, art_signpost_outline.py: a plain solid shape through the smoothing gives a gap and a grey line, so the outlines might have been a boosted halo.
  Rejected: on 17 a plain constant-distance line fits as well (r 0.61 both; error 50.6 against 52.8), and the page's lines are straight, crisp and open at the corners.
- art_signpost_undo.py: page thresholded to black/white (rays removed), smoothed again. Over the whole post this does no better than distance from ink alone, and the remake has a
  halo round the post that the page lacks.
- art_signpost_dots.py: for the free dots of 39 (2 of 3 pass the distance limit) it works: ring and rays come back, r 0.72, rays beyond distance alone 0.61. It peaks at angle step 30
  (15: 0.37, 45: -0.03, 60: 0.44) and tensor smoothness 2.3 (1.1: 0.38, 3: 0.29), the values found on the mayfly. T was chosen on this post, the angle was not.
  So there the picture before the smoothing was just plain dots. Only two dots.

## Signpost source search: not found
results/signpost_shape_17.png and _39.png are cleaned shapes for a reverse image search. Commons throttled the search API and thumbnails (429), Geograph's robots.txt bars
Anthropic agents, and the fandom wiki refused (403); none was worked around. Five Commons category pages list 354 photos, checked by title only; no lead.
Both shapes have three bars that shorten in the same order (wide, medium, small) with similar spacing ratios (about 1.6 and 1.7), but the small bar tilts differently.
They may be one kind of object, or one object from two sides; not tested.

## Old Commons searched by title (art_commons_titles.py, art_commons_find.py, art_commons_page.py; results/art_commons_candidates.txt)
The Internet Archive holds monthly copies of Wikimedia Commons with a title list per day. Lists for uploads before 2014 are fetched and searched for signpost-like titles in several
languages; the candidates are year-dated file names, best titles first. No photo has been looked at yet: single photos cannot be taken out of the archives from this environment and Commons throttles
it. Known gaps: September 2012 and some days of 2004-2007 were not served. A photo whose title does not mention a post or cross is missed.

## Stars on the ladies, images 10-13 (art_ladies_stars.py; results/art_ladies_stars.txt, .png)
One drawing on all four pages (r 0.98), one half mirrored to make the other (r 0.99), native pixels about 150 dpi. Taking the darkest-common part of the four pages and of the mirror
image removes the text. That leaves about eight clear stars on the left of the text panel, each with its mirror twin, 1-6 levels deep. The eight were picked by eye. Their
angles are too ragged to test: no step from 22.5 to 90 deg stands out (30 deg: p 0.26). So the look fits the smoothing filter, but the 30 deg signature is not confirmed here.
Two earlier automatic counts (171 and 55 "specks") were mostly scraps of text and were discarded.
The candidate page now links titles containing "^" to a Commons search, because the real character is unknown.

## Is the ladies picture traced from Blake? (results/art_ladies_clean.png: the drawing with the text removed)
Looked by eye through small page images of four public-domain books on archive.org: Jerusalem (1877 facsimile, 100 plates), America, The Drawings and Engravings of William Blake (1922) and
The Engravings of William Blake (1912). Page images were picked by darkness, so a pale picture page could have been skipped. No match. Closest: Jerusalem plate 81 (nude, arm across the chest, but short
hair, separate legs) and plate 32 (Vala under a raised veil, but in profile with the arm raised). This does not rule Blake out: Visions, Thel, Milton, Urizen, Night Thoughts, the Dante and
Milton watercolours are not or only partly covered. The Blake Archive refuses automated visits and was not used.

## Signposts by a stile or fence (art_commons_stiles.py; results/art_commons_stiles.txt)
The 238 best titles of the first list were checked by eye by the project owner: none is the source. A half-remembered stile and fence gave a second list: 455 new titles with a stile, fence or gate and a
sign or post, plus 62 that were in the first list's fold-out.

## Undoing the smoothing on LP1 (art_lp1_native.py, art_lp1_collapse.py, art_lp1_grid.py, art_lp1_undo.py; results/art_lp1_*.txt, results/lp1_undone_*.png, lp1_undo_before_after.png)
LP1 = images 0-16. Four soft-shaded drawings: tree (3-4), bearded man (6-9), ladies (10-13), lying figure (14-16). Hard-edged enlargement undone: ladies 900x1350 per page (150 dpi), tree 660x990 (110), man
629x943 (105); the lying figure shows none. art_lp1_native.py found only the last enlargement of some (e.g. 1740 for the tree); art_lp1_collapse.py and art_lp1_grid.py give the sizes used.
G'MIC 1.5.7.1 smoothing is undone by repeated correction; three different starts reach the same answer everywhere, so little is ambiguous under this recipe.
Control with a known answer (public-domain drawing, same filter, enlargement and JPEG): mean error 4.1 -> 1.2 levels, fine detail r 0.982 -> 0.998, grain 8.7 -> 11.5 (truth 11.5) with the right strength;
with a wrong strength error 1.9-3.8 and grain r 0.94-0.97.
LP1 result: outlines hardly change (mean change 2-5 levels); streaks in the soft shading become grain.
Leftover misfit falls from 0.5-1.6 levels at the menu strength 1.1 to 0.04-0.24 at 2.3 on man, ladies, cloth and tree; 1.6 does as well where tried (man, cloth). On controls a too-weak setting also leaves
a large misfit (0.4) and a too-strong one does not, so this points to 'stronger than 1.1', not to an exact value.
Limits: controls that were never smoothed (or only blurred) also gain grain when 'undone' (11.7 -> 17.7; blur 0.6: 7.5 -> 11.8), so the grain is evidence only if the filter was used. A blurred control
can be fitted about as well (0.09-0.27) as the pages, so the fit does not prove the filter on LP1. Whatever came before the smoothing is not undone.

## LP1: whole pages reversed (art_lp1_pages.py, art_lp1_fit.py, art_lp1_fit2.py, art_lp1_sides.py; results/lp1_reversed/NN.png, results/art_lp1_pages.txt, art_lp1_sides.txt, native_art/lp1_grids/)
These replace the earlier cropped and blanked results/lp1_undone_*.png. Every page comes from its own pixels only: no mirroring, no blanked panel, nothing shared between pages.
Mirroring would have been wrong for the tree (left against mirrored right r 0.969, 41-49 clear differences) and the bearded man (no mirror symmetry); only the ladies are true mirror copies (r 0.999, none).
Only the correction from the native grid is added to the page, runes are left exactly as printed, and where the grid does not describe the page the correction is withheld (0-6 % of the art's ink; tree 11-13 %;
image 10 12 %, because that page was resampled once more). The tree and the man were enlarged twice (660 -> 1740 and 630 -> 1771 -> page). Pages 0 and 2 hold only text.
Strength 2.3 is a working value (see the section above), and the grain is real only if this filter was used. The cicadas and the vine (image 1) are clean black-and-white art with no sign of the filter: treat
their reversal as a formality.

## Halos in the reversed LP1 pages (art_lp1_halo.py, art_lp1_faint.py; results/art_lp1_halo.txt, art_lp1_faint.txt, lp1_halo_check.png)
The first version of results/lp1_reversed sharpened a faint line that runs parallel to the ink (about 7-12 native pixels out) into visible dashes: on image 3 marks of 6+ levels in that band rose from 1.0 % to 5.6 %.
The faint line itself is on the original pages (1-6 levels). Hardly anything was put on pure white paper (at most 0.2 % of it). art_lp1_faint.py, run after art_lp1_pages.py, puts near-blank paper back as printed;
the band is at 1.0 % again. Grain in the soft shading is unchanged and still depends on the filter being the right one. lp1_halo_check.png: page left, reversed right, darkness x15.

## base60_tree_base59.py (results/base60_tree_base59.txt) - the "base-59 reading" is a tree: CONFIRMED
The block uses exactly 59 symbols: 0-9, A-Z, a-x without 'f' ('f' never occurs). Read as base 59 in that 59-symbol
alphabet, the pointers i -> V[i] form ONE rooted tree: a single component whose only cycle is the fixed point
V[189] = '3C' = 189; 95 leaves, depth 38. A random 256-value array does this 0.33-0.39% of the time (p ~ 0.004; the
reading is the natural one for a 59-symbol alphabet, not the result of a search). Plain base 60 (2 components) and
base 59 with f counted as a digit (4-5 components) are not trees, which is why base60_functional_graph.py saw nothing.
Transcription errors in lp.json, now FIXED there (checked on the JPGs: 'l' rises 6-7 px above the digits, 'I'/'L'/'1' do not):
cell 45 '1L' is 1l, 50 '0L' is 0l, 165 '0l' is 0I, 172 '2s' is 2S, 246 '3i' is 3I. The tree holds with either reading.
Earlier base-60 tests (base60_block_rsa, ec_points, ed448_points) used the 5 wrong cells and the base-60 values.

## base59_tree_read.py (results/base59_tree_read.txt)
The base-59 tree read in tree order: preorder, postorder, breadth-first and in-order walks from root 189, children
ascending or descending; nodes visited and the values at them, rendered as GP runes (mod 29), letters (mod 26), ASCII.
Composition is identical for every walk (each visits 0-255 once), so only order-sensitive scores are used: English
bigram log-likelihood (Blake; real English -2.5, random -4.9), steps of +/-1, share of ascending steps; reference 2000
uniform random rooted trees walked the same way. All 48 scores within |z| < 1.8; bigram scores -4.8 to -5.1. No text,
no counting runs: read in walk order the block looks like any random tree.

## base59_tree_wisdom.py (results/base59_tree_wisdom.txt)
The base-59 tree combined with the 2013 CicadaOS wisdom/folly file (3,368 bytes, identical): byte substitution by
each walk order (and inverse) and by the parent map; XOR with walk orders and with the parent values; 256-byte chunks
transposed by each walk (and inverse); tree decoding (each byte picks a child, a leaf outputs its number). Scored by
printable share, longest printable run, zlib ratio, English letter bigrams, file magics; reference 1,000 uniform random
rooted trees. 23 variants, 91 scores: largest |z| 2.0 (chance for 91), no magic. (Importing base59_tree_read reruns
that script; its output is cut from this results file.)

## base59_3301.py (results/base59_3301.txt)
3301 in the number block, base-60 and base-59 readings: adjacent values (33, 1), '3301' in the values written out,
'3301' in the block as one big number, contiguous runs summing to 3301, total, tree paths (base 59); 5,000 random
blocks each. One hit: values #191-193 written out, 33 | 0 | 155 (cells 0X 00 2Z) contain '3301' across a value
boundary (P 0.04-0.05 for that check, 12 checks run: chance). Big number: 0 (random 0.06-0.09). Runs summing to 3301:
3 in base 60 (random 1.8, P .27), 0 in base 59. Totals 33006 (base 60) and 32499 (base 59). Nothing beyond chance.

Little-endian base-60 reading (pair 'ab' = 60*b + a; a table circulated with three 3301s): reproduced exactly from
lp.json. 3301 = '1t', at cells 32, 111, 197. 20 distinct pairs occur 3+ times; with 58 first digits '1' and 7 second
digits 't', 1t is expected 1.6 times and P(>= 3) = 0.20 (digits shuffled). 3302 ('2t') also occurs 3 times. Chance.

## base59_tree_doublets.py (results/base59_tree_doublets.txt)
Doublet analogue using only the tree and the written layout (values matter only as pointers; an earlier version
compared values mod 29/59/60, which is meaningless for pointers, and was replaced). Text: written neighbours equal at
0.19x chance. Tree: child written next to its parent 2 vs 2.0; same printed row (8 cells) 7 vs 7.0; same page 76 vs
86.5 (P .09); adjacent cells siblings 0 vs 1.0; mean written distance child-parent 85 vs 86. Reference 5,000 uniform
random rooted trees. The tree's edges ignore the written layout; nothing like the doublet suppression.

## base59_tree_factor.py (results/base59_tree_factor.txt)
Is the base-59 tree a factorization? A factor tree has no one-child nodes (this one has 92) and each node is the
product of its children (0 here). Along edges, one label divides the other 8 (labels 0-255; random 9.3) or 13 (labels
1-256; random 9.4, P .14); labels differ by one prime factor 5 (random 3.8, P .33). Root 189 = 3^3 * 7. Not a factor
or divisor tree.

## lag_affine_scan.py (results/lag_affine_scan.txt, lag_affine_scan_join.txt)
Check of a reported scan: c[i] = a + b*c[i-L] (mod 29) for pairs inside words, L 1-8, a 0-28, b 1-28 (6,496
relations). Reproduced exactly with words split at line ends joined ('join'): L=6, a=24, b=-2, 77 hits vs 43.7,
z +5.13 (pieces counted separately: 58 vs 33.3, z +4.36, still first). The z is for one relation; the best of the scan
on 1,000 null texts (random runes in the same word lengths; runes shuffled among words) averages z 4.0 (sd 0.4), so
search-adjusted p = 0.011-0.017 (joined) or 0.19 (split). Both halves show the excess (z +3.9 / +3.35 joined), but that
is expected once the total is large, so it is not a replication. Middle tier: suggestive, not established.

## four_zones_check.py, four_zones_u23.py, four_zones_u23_narrow.py (results/ same names)
Check of an outside claim: four key-reuse zones, 1,729 pairs, LLR +59.1 nats vs solved-LP prime differences. Rebuilt
here (his script was not available): U15 651 pairs +23.1, U33B (mirror +15, pages 33-39) 504 pairs +9.5 (19.3 expected
if exact), U54 135 pairs +11.1 (5.2 expected); each claimed shift ranks 1 of 29. U23 (pages 23-26, listed as having no
program in the author's December report): d[u] + d[u-44] - 23, u mod 101 in [0, 44), cyclic mod 1021: 440 pairs +16.5
(450 with the last partial frame, +16.1). Pooled +60, so the numbers reproduce.
Price of U23: broad scan (any lag, any phase, mirrors; period 101 and window 44 granted): shuffled sections average a
best of 18.4, so it is noise-level; and it is not the winner there. Tidy family (window = lag, phase 0, P 50-120,
L 14-60, sum or difference): it is the winner, P 0.002 (0 of 400 shuffles). The tidy family was defined after seeing the
cell, so: suggestive. Both halves positive (+6.4, +9.7), as expected once the total is high.
Deconvolution: difference histograms fix only |F(k)|. With phases borrowed from solved LP, uniform noise already gives
r = +0.58 (5-95% 0.36 to 0.77); the three known zones give +0.95. Perfect magnitudes with random phases give r = 0.
(Phase source in the author's method unknown.) chi2(56) = 30.8 is a better fit than 99.75% of draws from a true model.

### zones_free_scan.c / .py (results/zones_free_scan.txt) - correction to the four-zone verdict above
Everything free at once (lag 1-60, period 30-120, any phase, width 10-60, shift, sum or difference, plus mirrors),
real vs shuffled sections. U15: real best 24.1 and it is the report's own rule (lag 28, +24, period 80); shuffled best
15.7 sd 1.3, max 20.4 of 61 -> p < 0.017, ~1e-4 by Gumbel extrapolation, ~1e-3 over 13 sections. SURVIVES.
U33B (9.5), U54 (11.1): shuffled sections beat the claimed score in every run (40, 12); the real sections' own winners
are other, equally ordinary rules. U23 (16.5): P 0.08, and not found here (the scan does not wrap around the section).
So only U15 stands on its own; the other three are not evidence unless their rules were fixed in advance. "Rank 1 of 29
shifts" in the entry above is not support, since the shift was chosen by the same search.
