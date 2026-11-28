# Round 2 - Solver report

Ciphertext: 40 clauses, 604 words, 2,201 runes. Compared with the unsolved pages (`UNS`: 168 clauses, 2,896 words,
12,956 runes). Scripts: `solver_scripts/` (`load.py` builds both texts with the same clause/word/rune nesting).

Uncertainties: "block z" is against 400 random contiguous clause-aligned blocks of the unsolved pages holding 604
words (`compare.py`). For rates I also give exact binomial p-values, and for frequency statistics the iid sd for
2,201 uniform runes, because the block sd of the mean GP value (0.27) is much smaller than the iid value (0.73).

## Comparison with the target table

| # | Finding | Unsolved | Round 2 | Match? |
|---|---|---|---|---|
| 1 | Doublets | 0.66% all; 0.63% in words; 0.81% at gaps | 1.00% (22/2200); 1.06% (17/1597) in words; 0.83% (5/603) at gaps | Partly. They are suppressed (vs 3.45% random, p = 3e-16), but the in-word rate is about 1.7 times the unsolved rate: block z +2.6, binomial p = 0.04 against 0.63%. The gap rate matches (z +0.1). |
| 2 | Doublet place in word | random positions (19/52/29% of 63) | 9/4/4 (first/mid/last). Expected from R2's own word lengths: 37/36/27%; chi2 p = 0.37 | Yes (random places; R2's shorter words push more pairs to first or last) |
| 3 | Rune frequencies | chi2 26 / 28 df; mean GP 51.6 | chi2 42.0 (p = 0.044, block z +2.3); mean GP 49.6 (-1.95 iid sd from the flat 51.03); IoC 1.0063 (+1.8 iid sd) | Weak mismatch: slightly less flat |
| 4 | F share | 3.5% | 3.45% | Yes |
| 5 | Word lengths 1..9,10+ | .029 .155 .249 .177 .109 .088 .075 .054 .027 .038, mean 4.47 | .023 .267 .281 .172 .101 .089 .046 .012 .002 .007, mean 3.64 | **No.** Mean z -13, 2-rune share z +13.6, share of 7+ runes .067 vs .193 (z -11). This shape is English in LP spelling (solved LP: 2-share .241, mean 4.03), not the unsolved shape. |
| 6 | Word-length order | lag-1 -0.015; clause-final 4.2 | lag-1 -0.011 (shuffle sd 0.041); clause-final 3.93 (block z -1.6); first word 3.55 | Yes for lag-1 (no English-style anticorrelation). Clause-final words are short in both. |
| 7 | Same rune 5 apart in words | 4.9% (z +3.7); gaps 3.46% | 3.66% (6/164); gaps 3.40% | Not testable: only 164 in-word lag-5 pairs. 6 hits is consistent with both 4.9% (p = 0.59) and 3.45%. Gaps match. |
| 8 | Short clauses with prime sum | 18/54 (33%) | 2/19 (10.5%) | No (weak): binomial p = 0.048 against 1/3; consistent with chance (~15%) |
| 9 | Clause lengths | sentence-like, 2 one-word clauses | 15.1 ± 11.4 words per clause (unsolved 17.2 ± 16.3); 0 one-word; 6 two-word heading-like clauses | Yes |
| 10 | Periodic key | none, P 1-100 | none: max periodic IoC for P 1-100 is at the shuffled-control level, raw (1.075 vs 1.076 ± 0.014) and autokey-removed (1.097 vs 1.091 ± 0.015); also none for P ≤ 200 by word index | Yes |
| 11 | Pass-through rune | none | none (no rune fits a pass-through model better than flat: best dLL 0.0) | Yes |
| 12 | Exact repeats | one 6-rune repeat | no repeats of 5 or more runes; 3 repeated 4-grams (3.4 expected), 99 trigrams (99 expected) | Yes (at this sample size) |

## Other differences found

1. **Non-stationary frequencies: the clearest cipher-level difference.** The last ~550 runes (from about rune 1650,
   the last four or five clauses) have IoC 1.097, against an iid sd of 0.014 (z ≈ 7). In a scan over all 550-rune
   windows, none of 300 shuffled controls reached that maximum. The unsolved pages' highest 550-rune window is 1.041.
   - The mean GP value falls along the text: its correlation with position is -0.073 (z -3.4). On the unsolved pages
     it is +0.003. 150-rune windows near the end have mean GP 43-45.
   - Homogeneity of the first and second halves' rune counts: p = 0.02.
   - Doublets are denser at the end too (lag-1 equality ×29: 0.53 in the last part, 0.21 before).
   - A deconvolution of the unigram counts (EM over the key distribution, with solved-LP plaintext frequencies) gains
     no likelihood over a uniform key in the first three quarters (gain at the null level). In the last quarter it
     gains 21.8 for an additive key (null 9.6 ± 2.1) and 29.2 for a multiplicative key (null 10.9 ± 2.2). So the key's
     distribution, or the key's mixing, gets weaker near the end. This leaves no periodic, positional, or
     previous-rune structure there that I could use (periodic IoC in that part is at the null level).
   - Rune U is over-represented there (34 against 19 expected).
2. **Difference stream.** In-word c[i]−c[i−1] is flat except for a shortage of zeros (×29: R2 0.31 in words, 0.24 at
   gaps; unsolved 0.18 and 0.23). The same shape, a little weaker in R2. No clause-boundary doublets (0/39).
3. **Lag-2 in words:** 4.17% (1007 pairs, z +1.6 vs blocks; unsolved 3.48%). Not significant.
4. **Conditional IoC** (contexts: previous rune, rune two back, next rune, position, position from end, word length,
   (length, position), previous difference): nothing in R2 (|z| ≤ 2.0). On the unsolved pages c|previous rune
   stands out (z +16) because of the doublet shortage. R2's weaker shortage and smaller sample would give only about
   +1 sd, so this is not a separate difference.
5. **Within-word equalities** of runes and of differences (non-adjacent): at chance in both texts. This rules out
   per-word keys.
6. **Word-length crib against the solved LP plaintext.** The longest exact run of word lengths shared with the solved
   pages is 10 words, against a maximum of 6-9 for 20 shuffles of R2's word lengths. That is suggestive at most, and
   no cipher model made the aligned cribs give a structured key.

Summary: R2 reproduces the flat, aperiodic, pass-through-free, doublet-suppressed (difference-zero-shortage) surface of
the unsolved pages. It differs in four ways:
- word-length distribution (English LP spelling rather than the unsolved pages' long-word shape);
- weaker doublet suppression inside words;
- no prime-sum excess in short clauses;
- a non-stationary key that leaves the final quarter measurably non-flat.

The lag-5 excess cannot be judged at this size.

## Attack attempts (none succeeded)

All were scored by the IoC of the candidate plaintext (English in runes ≈ 1.78; English running key on English ≈ 1.06).
Nothing reached 1.2 except artifacts where key zeros were masked down to a handful of positions.

- Periodic Vigenère/Beaufort/multiplicative keys on raw and difference streams, P 1-200, by rune index and by word
  index.
- Linear filters c[i] + a1 c[i−1] + a2 c[i−2] (all a1, a2). Ciphertext autokey c[i] + b·c[i−L] for L ≤ 399, all b.
- Known streams: primes, totients p−1, p+1, naturals, squares, triangular numbers, Fibonacci, prime gaps, GP values
  (raw and with zeros mod 29 removed). Applied to c, to the continuous difference stream, and to differences
  restarted per word and per clause. Ops: subtract, add, reverse-subtract, multiply by the inverse, exponent root.
  Indexed by global rune, word index, in-word position and in-clause position, at all offsets up to about 15,700
  (global) or 3,000 (others).
- More streams: φ(n), σ(n), τ(n), π(n), digit sums, digit sums of primes, digits of π, e and √2, Catalan numbers,
  products and sums of primes and totients, p², p·i. Additive and multiplicative, on c and d.
- Quadratic progressive keys a·i² + b·i (all a, b), additive and multiplicative (with constant), over five
  indexings.
- LP as running key: the whole LP rune stream, the solved plaintext, both reversed, and their GP values, ±, ×, on c
  and d.
- Plaintext autokey c = s·p[i] + a·p[i−L] for L ≤ 60, all a, both signs, with the primer chosen by unigram likelihood.
- Crib dragging: the word-length matches with the solved LP plaintext, tested for key structure under the additive,
  subtractive, multiplicative, difference-additive and difference-multiplicative models, and against all the streams
  above with an affine multiplier. Best fit 9/22 key values, which is within chance for the size of the search.
- Exponent-class test (orbits of x → x^e): does not fit.

**Not decrypted.** No `solver_decryption.txt` was written. The search was bounded and stopped here. The most
promising lead for a further attempt is the weakening in the final quarter: a key whose distribution drifts, or a
generator that degenerates, as the index grows.
