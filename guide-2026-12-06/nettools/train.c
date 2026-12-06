// Fine-tune the H14 CReLU+PSQT net (Q=32 integer format) on blended targets.
// usage: train data.bin net0.txt out.json key=val ...
// keys: K (0=fit), lam (search vs result), lamu (net0-eval vs result for unlabeled), wa (anchor weight),
//       w8 w9 w7, ep, lr, ste (final STE epochs), seed, bs, l2a (pull to net0)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define H 14
#define F 128
typedef struct { unsigned char n; short ev0, s; unsigned char R, tag; unsigned gi; unsigned char f[24]; } Rec;
static Rec *D; static long N;
static double W1[F][H], B1[H], W2[H], PP[F], B2;
static double W10[F][H], PP0[F];
static double mW1[F][H], vW1[F][H], mB1[H], vB1[H], mW2[H], vW2[H], mP[F], vP[F], mB2, vB2;
static double gW1[F][H], gB1[H], gW2[H], gP[F], gB2;
static int QQ = 32, DIST = 0;
static int dead(int f) { return (f >= 28 && f < 32) || (f >= 64 && f < 68); }
static double sig(double x) { return 1.0 / (1.0 + exp(-x)); }
static double rd(double x) { return floor(x + 0.5); }
static double par(int argc, char **argv, const char *k, double d) {
  size_t L = strlen(k);
  for (int i = 4; i < argc; i++) if (!strncmp(argv[i], k, L) && argv[i][L] == '=') return atof(argv[i] + L + 1);
  return d;
}
static int iW1[F][H], iB1[H], iW2[H], iP[F], iB2;
static void quant(void) {
  for (int f = 0; f < F; f++) for (int j = 0; j < H; j++) { double x = dead(f) ? 0 : rd(W1[f][j]); if (x > 42) x = 42; if (x < -43) x = -43; iW1[f][j] = (int)x; }
  for (int f = 0; f < F; f++) { double x = dead(f) ? 0 : rd(PP[f]); if (x > 42) x = 42; if (x < -43) x = -43; iP[f] = (int)x; }
  for (int j = 0; j < H; j++) { iB1[j] = (int)rd(B1[j]); iW2[j] = (int)rd(W2[j]); }
  iB2 = (int)rd(B2);
}
static long ieval(const Rec *r) {
  long acc[H], z = 0, ps = 0;
  for (int j = 0; j < H; j++) acc[j] = iB1[j];
  for (int i = 0; i < r->n; i++) { int f = r->f[i]; for (int j = 0; j < H; j++) acc[j] += iW1[f][j]; ps += iP[f]; }
  for (int j = 0; j < H; j++) { long a = acc[j] < 0 ? 0 : (acc[j] > QQ ? QQ : acc[j]); z += iW2[j] * a; }
  long q = z >= 0 ? z / QQ : -((-z + QQ - 1) / QQ);
  return q + 4 * ps + iB2;
}
static double K, lam, lamu;
static double target(const Rec *r) {
  if (r->R == 255 || DIST) return sig(r->ev0 / K);
  double R = r->R / 2.0;
  if (r->s != -32768) return lam * sig(r->s / K) + (1 - lam) * R;
  return lamu * sig(r->ev0 / K) + (1 - lamu) * R;
}
static int isval(const Rec *r, long i) { return r->R == 255 ? (i % 50 == 0) : ((r->gi / 10) % 10 == 3); }
static void report(const char *tag) {
  quant();
  double se[4] = {0}, se0[4] = {0}, cnt[4] = {0}, sa = 0, na = 0, sd = 0;
  for (long i = 0; i < N; i++) {
    Rec *r = &D[i]; if (!isval(r, i)) continue;
    long z = ieval(r);
    if (r->R == 255) { sa += (double)(z - r->ev0) * (z - r->ev0); na++; continue; }
    double R = r->R / 2.0, p = sig(z / K), p0 = sig(r->ev0 / K);
    int t = r->tag; se[t] += (p - R) * (p - R); se0[t] += (p0 - R) * (p0 - R); cnt[t]++;
    sd += fabs((double)(z - r->ev0));
  }
  double ct = cnt[1] + cnt[2] + cnt[3];
  printf("%s val MSE vs result: L8 %.5f (net0 %.5f) L9 %.5f (%.5f) L7 %.5f (%.5f) | all %.5f (%.5f) | mean|dz| %.1f cp | anchor rmse %.1f cp\n",
    tag, se[1] / cnt[1], se0[1] / cnt[1], se[2] / cnt[2], se0[2] / cnt[2], se[3] / cnt[3], se0[3] / cnt[3],
    (se[1] + se[2] + se[3]) / ct, (se0[1] + se0[2] + se0[3]) / ct, sd / ct, sqrt(sa / (na + 1e-9)));
  fflush(stdout);
}
int main(int argc, char **argv) {
  FILE *fd = fopen(argv[1], "rb"); fseek(fd, 0, SEEK_END); long sz = ftell(fd); fseek(fd, 0, SEEK_SET);
  D = malloc(sizeof(Rec) * (sz / 11 + 1)); N = 0;
  unsigned char hdr[11];
  while (fread(hdr, 1, 11, fd) == 11) {
    Rec *r = &D[N]; r->n = hdr[0]; memcpy(&r->ev0, hdr + 1, 2); memcpy(&r->s, hdr + 3, 2); r->R = hdr[5]; r->tag = hdr[6]; memcpy(&r->gi, hdr + 7, 4);
    if (fread(r->f, 1, r->n, fd) != r->n) break; N++;
  }
  fclose(fd);
  FILE *fn = fopen(argv[2], "r");
  for (int j = 0; j < H; j++) for (int f = 0; f < F; f++) { int x; fscanf(fn, "%d", &x); W1[f][j] = W10[f][j] = x; }
  for (int f = 0; f < F; f++) { int x; fscanf(fn, "%d", &x); PP[f] = PP0[f] = x; }
  for (int j = 0; j < H; j++) { int x; fscanf(fn, "%d", &x); B1[j] = x; }
  for (int j = 0; j < H; j++) { int x; fscanf(fn, "%d", &x); W2[j] = x; }
  { int x; fscanf(fn, "%d", &x); B2 = x; } fclose(fn);
  QQ = (int)par(argc, argv, "Q", 32); DIST = (int)par(argc, argv, "dist", 0);
  for (int f = 0; f < F; f++) for (int j = 0; j < H; j++) { W1[f][j] *= QQ / 32.0; W10[f][j] = W1[f][j]; }
  for (int j = 0; j < H; j++) B1[j] *= QQ / 32.0;
  K = par(argc, argv, "K", 0); lam = par(argc, argv, "lam", 0.7); lamu = par(argc, argv, "lamu", 0.7);
  double wa = par(argc, argv, "wa", 0.3), w8 = par(argc, argv, "w8", 1), w9 = par(argc, argv, "w9", 1), w7 = par(argc, argv, "w7", 0.5);
  int EP = (int)par(argc, argv, "ep", 6), STE = (int)par(argc, argv, "ste", 2), BS = (int)par(argc, argv, "bs", 1024);
  double LR = par(argc, argv, "lr", 0.03), l2a = par(argc, argv, "l2a", 0);
  unsigned seed = (unsigned)par(argc, argv, "seed", 1);
  if (K == 0) {  // fit K so that sigma(ev0/K) predicts the result best
    double bestK = 0, best = 1e9;
    for (double k = 60; k <= 600; k += 10) {
      double se = 0; long c = 0;
      for (long i = 0; i < N; i++) { Rec *r = &D[i]; if (r->R == 255) continue; double d = sig(r->ev0 / k) - r->R / 2.0; se += d * d; c++; }
      if (se / c < best) { best = se / c; bestK = k; }
    }
    K = bestK;
  }
  printf("N=%ld K=%.0f lam=%.2f lamu=%.2f wa=%.2f w8=%.1f w9=%.1f w7=%.1f ep=%d ste=%d lr=%.3f l2a=%g\n", N, K, lam, lamu, wa, w8, w9, w7, EP, STE, LR, l2a);
  long *idx = malloc(sizeof(long) * N); long nt = 0;
  for (long i = 0; i < N; i++) if (!isval(&D[i], i)) idx[nt++] = i;
  report("init ");
  double b1p = 0.9, b2p = 0.999; long step = 0;
  srand(seed);
  for (int ep = 0; ep < EP + STE; ep++) {
    int ste = ep >= EP;
    for (long i = nt - 1; i > 0; i--) { long j = ((long)rand() * 32768 + rand()) % (i + 1); long t = idx[i]; idx[i] = idx[j]; idx[j] = t; }
    double lr = ste ? LR * 0.15 : LR * (0.55 + 0.45 * cos(M_PI * ep / EP));
    for (long b0 = 0; b0 < nt; b0 += BS) {
      memset(gW1, 0, sizeof gW1); memset(gB1, 0, sizeof gB1); memset(gW2, 0, sizeof gW2); memset(gP, 0, sizeof gP); gB2 = 0;
      double wsum = 0;
      for (long q = b0; q < nt && q < b0 + BS; q++) {
        Rec *r = &D[idx[q]];
        double w = r->R == 255 ? wa : (r->tag == 1 ? w8 : r->tag == 2 ? w9 : w7);
        if (w == 0) continue;
        double acc[H], h[H], z = 0, ps = 0;
        for (int j = 0; j < H; j++) acc[j] = ste ? rd(B1[j]) : B1[j];
        for (int k = 0; k < r->n; k++) { int f = r->f[k]; for (int j = 0; j < H; j++) acc[j] += ste ? rd(W1[f][j]) : W1[f][j]; ps += ste ? rd(PP[f]) : PP[f]; }
        for (int j = 0; j < H; j++) { h[j] = acc[j] < 0 ? 0 : (acc[j] > QQ ? QQ : acc[j]); z += (ste ? rd(W2[j]) : W2[j]) * h[j]; }
        z = z / QQ + 4 * ps + (ste ? rd(B2) : B2);
        double p = sig(z / K), t = target(r);
        double g = 2 * w * (p - t) * p * (1 - p) / K;
        wsum += w;
        gB2 += g;
        for (int k = 0; k < r->n; k++) gP[r->f[k]] += 4 * g;
        for (int j = 0; j < H; j++) {
          gW2[j] += g * h[j] / QQ;
          if (acc[j] > 0 && acc[j] < QQ) { double gh = g * W2[j] / QQ; gB1[j] += gh; for (int k = 0; k < r->n; k++) gW1[r->f[k]][j] += gh; }
        }
      }
      if (wsum == 0) continue;
      step++; double c1 = 1 - pow(b1p, step), c2 = 1 - pow(b2p, step);
#define ADAM(w, m, v, g, s) { double gg = (g) / wsum; m = b1p * m + (1 - b1p) * gg; v = b2p * v + (1 - b2p) * gg * gg; w -= lr * (s) * (m / c1) / (sqrt(v / c2) + 1e-12); }
      for (int f = 0; f < F; f++) {
        if (dead(f)) continue;
        for (int j = 0; j < H; j++) { if (l2a > 0) gW1[f][j] += l2a * wsum * (W1[f][j] - W10[f][j]); ADAM(W1[f][j], mW1[f][j], vW1[f][j], gW1[f][j], 1); if (W1[f][j] > 42.4) W1[f][j] = 42.4; if (W1[f][j] < -43.4) W1[f][j] = -43.4; }
        if (l2a > 0) gP[f] += l2a * wsum * (PP[f] - PP0[f]);
        ADAM(PP[f], mP[f], vP[f], gP[f], 1); if (PP[f] > 42.4) PP[f] = 42.4; if (PP[f] < -43.4) PP[f] = -43.4;
      }
      for (int j = 0; j < H; j++) { ADAM(B1[j], mB1[j], vB1[j], gB1[j], 1); ADAM(W2[j], mW2[j], vW2[j], gW2[j], 3); }
      ADAM(B2, mB2, vB2, gB2, 1);
    }
    char t[32]; sprintf(t, "ep%-3d", ep + 1); report(t);
  }
  quant();
  FILE *fo = fopen(argv[3], "w");
  fprintf(fo, "{\"W1q\": [");
  for (int j = 0; j < H; j++) { fprintf(fo, "%s[", j ? "," : ""); for (int f = 0; f < F; f++) fprintf(fo, "%s%d", f ? "," : "", iW1[f][j]); fprintf(fo, "]"); }
  fprintf(fo, "], \"Pq\": ["); for (int f = 0; f < F; f++) fprintf(fo, "%s%d", f ? "," : "", iP[f]);
  fprintf(fo, "], \"B1q\": ["); for (int j = 0; j < H; j++) fprintf(fo, "%s%d", j ? "," : "", iB1[j]);
  fprintf(fo, "], \"W2q\": ["); for (int j = 0; j < H; j++) fprintf(fo, "%s%d", j ? "," : "", iW2[j]);
  fprintf(fo, "], \"B2q\": %d, \"K\": %.0f, \"Q\": %d}\n", iB2, K, QQ);
  fclose(fo);
  return 0;
}
