# Solver methods (round 2, for future rounds)

These are methods only. Scripts are in `round2/solver_scripts/`. `load.py` reads `ciphertext.json` and rebuilds the
unsolved pages with the same clause/word/rune nesting, so every test runs on both texts with the same code.

## Comparing with the unsolved pages
1. `stats.py` measures the brief's whole target table on any clause list. `compare.py` scores it against 400 random
   clause-aligned blocks of the unsolved pages with the same word count, and adds binomial and chi2 p-values.
   Caution: block sds can be much smaller than iid sds. For the mean GP value the block sd was 0.27, against 0.73
   for iid runes. Report both, and prefer the iid sd for marginal statistics.
2. The doublet-position test must use the expected first/mid/last shares from the round's own word lengths (computed
   in `extra.py`), not the unsolved pages' 27/51/22, because shorter words put more pairs at the ends.
3. `lag_by_gaps.py`: same-rune rate by lag and by number of gaps spanned, within clauses.
4. The lag-5 in-word test needs about 2,000 pairs to see the unsolved excess. Check the pair count before judging.
5. **Stationarity:** IoC, chi2 and mean GP value in sliding windows (150, 275, 550 runes), and the correlation of GP
   value with position. Judge the maximum window against the maximum over the same scan on shuffled ciphertext. Also
   test homogeneity of the halves' counts. A key that weakens or drifts shows up here, and only here.
6. Unigram deconvolution (`deconv_uni.py`): EM for the key distribution under c = p + k, k − p or p·k, with solved-LP
   plaintext frequencies, per window, against an EM null on uniform runes of the same size. It shows where the key's
   distribution stops being uniform.
7. Pass-through test (`passthrough.py`), as in the main analysis (models A and B).

## Structural probes
- Difference histograms in words and across gaps, and the clause-boundary doublet count.
- Conditional IoC (`condioc.py`) over eight contexts, on c and d, with a permutation null. Note what the doublet
  shortage alone contributes to the c|previous-rune context.
- Within-word non-adjacent equality of runes and of differences (`perunit.py`).
- In-word difference deconvolution (`deconv.py`). It overfits, so always compare with a null of the same size.
- Discrete-log residue counts of c and d (mod 2, 4, 7, 14), and orbit-class counts under x → x^e, for exponent
  ciphers.

## Attacks (all scored by candidate-plaintext IoC)
- `period.py`: periodic grouping P ≤ 200, by rune and by word index, on raw and difference streams.
- `linfilter.py`: two-tap linear filters; ciphertext autokey with multiplier, lags ≤ 399.
- `streams.py`, `streams2.py`, `streams3.py`: number-theoretic and constant-digit streams applied to c, d (continuous,
  per word, per clause) and the sum stream. Ops: ±, ×inverse, exponent root. Four indexings, wide offsets. Mask
  key-zero positions, but drop any result where masking leaves only a few positions (Catalan and prime-product
  streams become 0 mod 29 and give false IoC spikes).
- `poly.py`: quadratic progressive keys, five indexings.
- `lpkey.py`: LP ciphertext or plaintext (and reversed, and GP values) as a running key.
- `ptautokey.py`: plaintext autokey at lags ≤ 60, with the primer fitted per residue class. Large lags overfit, so
  judge against the lag trend.
- `crib_lp.py`, `crib_test.py`, `crib_streams.py`: find exact runs of word lengths shared with the solved LP
  plaintext (null: shuffled word lengths). Then test the aligned crib's implied key under several models and against
  every stream with an affine multiplier (vectorized sliding windows). Weigh the best match count against the size of
  the search.

## Verifying a break
Re-encrypt the recovered plaintext with the recovered rule and check that it reproduces every rune. List every free
choice (start value, gap and clause handling, zero-key rule).
