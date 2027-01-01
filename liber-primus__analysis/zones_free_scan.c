/* Free search for key reuse. t[s][v]: log-likelihood table per sign (0 difference, 1 sum). d[u] in 0..28, -1 none.
   copy: v = u - lag (1..60), u mod P in a window (any phase, width 10..60), P 30..120, shift 0..28.
   mirror: C+k with C-k or C-1-k, k up to K (10..P/2), centres C mod P, same P and shifts. */
#include <string.h>
static double T[4096];
double copy_scan(const int *d, int n, const double *t, int *arg) {
  double best = -1e9;
  for (int sg = 0; sg < 2; sg++) for (int L = 1; L <= 60; L++) for (int s = 0; s < 29; s++) {
    for (int u = 0; u < n; u++) { int v = u - L; T[u] = 0;
      if (v >= 0 && d[u] >= 0 && d[v] >= 0) { int x = (sg ? d[u] + d[v] : d[u] - d[v] + 29) - s; x = (x + 29) % 29; T[u] = t[sg * 29 + x]; } }
    for (int P = 30; P <= 120; P++) {
      double F[121], C[242]; memset(F, 0, sizeof F);
      for (int u = 0, r = 0; u < n; u++) { F[r] += T[u]; if (++r == P) r = 0; }
      C[0] = 0; for (int i = 0; i < 2 * P; i++) C[i + 1] = C[i] + F[i % P];
      int W = P < 60 ? P : 60;
      for (int w = 10; w <= W; w++) for (int p = 0; p < P; p++) { double x = C[p + w] - C[p];
        if (x > best) { best = x; arg[0] = sg; arg[1] = L; arg[2] = s; arg[3] = P; arg[4] = p; arg[5] = w; } } } }
  return best; }
double mirror_scan(const int *d, int n, const double *t, int *arg) {
  double best = -1e9;
  for (int sg = 0; sg < 2; sg++) for (int off = 0; off < 2; off++) for (int P = 30; P <= 120; P++) for (int c = 0; c < P; c++) {
    double a[29]; memset(a, 0, sizeof a);
    for (int k = 1 - off; k <= P / 2 - off; k++) {
      for (int m = c; m < n + P; m += P) { int u = m + k, v = m - off - k; if (u >= n || v < 0 || d[u] < 0 || d[v] < 0) continue;
        int x = sg ? (d[u] + d[v]) % 29 : (d[u] - d[v] + 29) % 29; for (int s = 0; s < 29; s++) a[s] += t[sg * 29 + (x - s + 29) % 29]; }
      if (k + off >= 10) for (int s = 0; s < 29; s++) if (a[s] > best) { best = a[s]; arg[0] = sg; arg[1] = off; arg[2] = s; arg[3] = P; arg[4] = c; arg[5] = k; } } }
  return best; }
