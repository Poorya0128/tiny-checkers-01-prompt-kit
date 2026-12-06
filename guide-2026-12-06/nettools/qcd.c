// Integer coordinate descent: tune a quantized net (clamp Q) so its integer eval matches the teacher eval ev0.
// usage: qcd data.bin start.txt Q passes out.txt
// start.txt: 14 rows of 128 W1, 128 Pq, 14 B1, 14 W2, B2
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define H 14
#define F 128
static int NP, NV; static unsigned char *nf; static unsigned char (*fe)[24]; static short *ev;
static int W1[F][H], P[F], B1[H], W2[H], B2, Q;
static int *acc; static long *zn; static int *ps; static double *wt;
static int *lst[F], nl[F];
static int dead(int f) { return (f >= 28 && f < 32) || (f >= 64 && f < 68); }
static inline int cl(int a) { return a < 0 ? 0 : (a > Q ? Q : a); }
static inline long fdiv(long z) { return z >= 0 ? z / Q : -((-z + Q - 1) / Q); }
static inline long evl(int i) { return fdiv(zn[i]) + 4 * ps[i] + B2; }
static void full(int i) {
  int *a = acc + (long)i * H; for (int j = 0; j < H; j++) a[j] = B1[j];
  int s = 0; for (int k = 0; k < nf[i]; k++) { int f = fe[i][k]; for (int j = 0; j < H; j++) a[j] += W1[f][j]; s += P[f]; }
  long z = 0; for (int j = 0; j < H; j++) z += (long)W2[j] * cl(a[j]); zn[i] = z; ps[i] = s;
}
static double obj(int lo, int hi) { double s = 0; for (int i = lo; i < hi; i++) { double d = evl(i) - ev[i]; s += wt[i] * d * d; } return s; }
static void stats(const char *t) {
  double se = 0, ae = 0; long mx = 0;
  for (int i = NP; i < NP + NV; i++) { long d = evl(i) - ev[i]; se += (double)d * d; ae += labs(d); if (labs(d) > mx) mx = labs(d); }
  printf("%s val rmse %.2f mae %.2f max %ld | train wobj %.4g\n", t, sqrt(se / NV), ae / NV, mx, obj(0, NP) / NP); fflush(stdout);
}
int main(int argc, char **argv) {
  FILE *fd = fopen(argv[1], "rb"); fseek(fd, 0, SEEK_END); long sz = ftell(fd); fseek(fd, 0, SEEK_SET);
  long cap = sz / 11 + 1; nf = malloc(cap); fe = malloc(cap * 24); ev = malloc(cap * 2);
  int n = 0; unsigned char hdr[11];
  while (fread(hdr, 1, 11, fd) == 11) { nf[n] = hdr[0]; memcpy(&ev[n], hdr + 1, 2); if (fread(fe[n], 1, nf[n], fd) != nf[n]) break; n++; }
  fclose(fd);
  // shuffle deterministically, then take train/val
  srand(3);
  for (int i = n - 1; i > 0; i--) { int j = ((long)rand() * 32768 + rand()) % (i + 1);
    unsigned char t = nf[i]; nf[i] = nf[j]; nf[j] = t; short e = ev[i]; ev[i] = ev[j]; ev[j] = e;
    unsigned char tf[24]; memcpy(tf, fe[i], 24); memcpy(fe[i], fe[j], 24); memcpy(fe[j], tf, 24); }
  NV = 100000; NP = n - NV; if (NP > 600000) NP = 600000;
  // move val block right after train block
  for (int i = 0; i < NV; i++) { int s = n - NV + i, d = NP + i; nf[d] = nf[s]; ev[d] = ev[s]; memcpy(fe[d], fe[s], 24); }
  int T = NP + NV;
  FILE *fn = fopen(argv[2], "r");
  for (int j = 0; j < H; j++) for (int f = 0; f < F; f++) fscanf(fn, "%d", &W1[f][j]);
  for (int f = 0; f < F; f++) fscanf(fn, "%d", &P[f]);
  for (int j = 0; j < H; j++) fscanf(fn, "%d", &B1[j]);
  for (int j = 0; j < H; j++) fscanf(fn, "%d", &W2[j]);
  fscanf(fn, "%d", &B2); fclose(fn);
  Q = atoi(argv[3]); int passes = atoi(argv[4]);
  acc = malloc(sizeof(int) * (long)T * H); zn = malloc(sizeof(long) * T); ps = malloc(sizeof(int) * T); wt = malloc(sizeof(double) * T);
  for (int i = 0; i < T; i++) { full(i); double e = ev[i] / 250.0; wt[i] = 1.0 / (1.0 + e * e); }
  for (int f = 0; f < F; f++) { nl[f] = 0; lst[f] = malloc(sizeof(int) * NP); }
  for (int i = 0; i < NP; i++) for (int k = 0; k < nf[i]; k++) { int f = fe[i][k]; lst[f][nl[f]++] = i; }
  stats("start");
  for (int pass = 0; pass < passes; pass++) {
    int acc_changes = 0;
    for (int f = 0; f < F; f++) {
      if (dead(f)) continue;
      for (int j = 0; j < H; j++) {
        for (int dl = -1; dl <= 1; dl += 2) {
          int nw = W1[f][j] + dl; if (nw > 42 || nw < -43) continue;
          double dob = 0;
          for (int q = 0; q < nl[f]; q++) { int i = lst[f][q]; int a = acc[(long)i * H + j];
            long dz = (long)W2[j] * (cl(a + dl) - cl(a)); if (!dz) continue;
            double o = evl(i) - ev[i]; double nn = fdiv(zn[i] + dz) + 4 * ps[i] + B2 - ev[i]; dob += wt[i] * (nn * nn - o * o); }
          if (dob < -1e-9) {
            W1[f][j] = nw; acc_changes++;
            for (int q = 0; q < nl[f]; q++) { int i = lst[f][q]; int *a = &acc[(long)i * H + j]; zn[i] += (long)W2[j] * (cl(*a + dl) - cl(*a)); *a += dl; }
            for (int i = NP; i < T; i++) { int has = 0; for (int k = 0; k < nf[i]; k++) if (fe[i][k] == f) { has = 1; break; } if (has) { int *a = &acc[(long)i * H + j]; zn[i] += (long)W2[j] * (cl(*a + dl) - cl(*a)); *a += dl; } }
            break;
          }
        }
      }
      for (int dl = -1; dl <= 1; dl += 2) {  // PSQT
        int nw = P[f] + dl; if (nw > 42 || nw < -43) continue;
        double dob = 0;
        for (int q = 0; q < nl[f]; q++) { int i = lst[f][q]; double o = evl(i) - ev[i], nn = o + 4 * dl; dob += wt[i] * (nn * nn - o * o); }
        if (dob < -1e-9) { P[f] = nw; acc_changes++; for (int q = 0; q < nl[f]; q++) ps[lst[f][q]] += dl;
          for (int i = NP; i < T; i++) for (int k = 0; k < nf[i]; k++) if (fe[i][k] == f) { ps[i] += dl; break; } break; }
      }
    }
    for (int j = 0; j < H; j++) {  // W2 and B1
      for (int dl = -1; dl <= 1; dl += 2) {
        double dob = 0;
        for (int i = 0; i < NP; i++) { long dz = (long)dl * cl(acc[(long)i * H + j]); if (!dz) continue; double o = evl(i) - ev[i], nn = fdiv(zn[i] + dz) + 4 * ps[i] + B2 - ev[i]; dob += wt[i] * (nn * nn - o * o); }
        if (dob < -1e-9) { W2[j] += dl; acc_changes++; for (int i = 0; i < T; i++) zn[i] += (long)dl * cl(acc[(long)i * H + j]); break; }
      }
      for (int dl = -1; dl <= 1; dl += 2) {
        double dob = 0;
        for (int i = 0; i < NP; i++) { int a = acc[(long)i * H + j]; long dz = (long)W2[j] * (cl(a + dl) - cl(a)); if (!dz) continue; double o = evl(i) - ev[i], nn = fdiv(zn[i] + dz) + 4 * ps[i] + B2 - ev[i]; dob += wt[i] * (nn * nn - o * o); }
        if (dob < -1e-9) { B1[j] += dl; acc_changes++; for (int i = 0; i < T; i++) { int *a = &acc[(long)i * H + j]; zn[i] += (long)W2[j] * (cl(*a + dl) - cl(*a)); *a += dl; } break; }
      }
    }
    for (int dl = -1; dl <= 1; dl += 2) { B2 += dl; double o1 = obj(0, NP); B2 -= dl; if (o1 < obj(0, NP)) { B2 += dl; acc_changes++; break; } }
    char t[32]; sprintf(t, "pass %d (%d changes)", pass + 1, acc_changes); stats(t);
    if (!acc_changes) break;
  }
  FILE *fo = fopen(argv[5], "w");
  for (int j = 0; j < H; j++) { for (int f = 0; f < F; f++) fprintf(fo, "%d ", W1[f][j]); fprintf(fo, "\n"); }
  for (int f = 0; f < F; f++) fprintf(fo, "%d ", P[f]); fprintf(fo, "\n");
  for (int j = 0; j < H; j++) fprintf(fo, "%d ", B1[j]); fprintf(fo, "\n");
  for (int j = 0; j < H; j++) fprintf(fo, "%d ", W2[j]); fprintf(fo, "\n%d\n", B2);
  fclose(fo);
  return 0;
}
