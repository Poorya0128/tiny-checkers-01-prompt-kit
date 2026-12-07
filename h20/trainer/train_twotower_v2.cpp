// Compression-Aware Two-Tower Perspective SCReLU NNUE Trainer v2
// Supports: STE-QAT (--qat-q), 2D NW-predictor smoothness (--smooth), L1 residual sparsity (--l1),
//           direct linear PST skip lane (--pst), antisymmetric W2 (--antisym-w2), custom --wmax, --epochs, --lambda.
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <dirent.h>
#include <omp.h>
#include <random>
#include <string>
#include <unordered_map>
#include <vector>

static inline double sig(double x) {
    if (x >= 0) return 1.0 / (1.0 + exp(-x));
    double e = exp(x);
    return e / (1.0 + e);
}

static inline bool is_dead(int f) {
    return (f > 27 && f < 32) || (f > 63 && f < 68);
}

static inline long long py_floordiv(long long a, long long b) {
    return a >= 0 ? a / b : -((-a + b - 1) / b);
}

struct Sample {
    unsigned char feats_us[24];
    unsigned char feats_th[24];
    unsigned char nfeats;
    int score;
    double R;
    int cnt[4];
    double t;
};

struct Rec {
    long long gi;
    std::string pos;
    int score;
    double R;
    int depth;
};

static std::vector<std::string> list_parts(const std::string& dir) {
    std::vector<std::string> out;
    DIR* d = opendir(dir.c_str());
    if (!d) return out;
    struct dirent* e;
    while ((e = readdir(d))) {
        std::string n = e->d_name;
        if (n.rfind("part-", 0) == 0 && n.size() > 4 && n.substr(n.size() - 4) == ".txt")
            out.push_back(dir + "/" + n);
    }
    closedir(d);
    std::sort(out.begin(), out.end());
    return out;
}

int main(int argc, char** argv) {
    std::vector<std::string> dirs;
    int H = 10, epochs = 60, min_depth = 4, time_cap = 480;
    int eg5_mult = 1, batch_size = 512;
    int qat_q = 0, qat_start = -1, wmax = 42, export_q = 0, buckets = 3;
    double lambda = 0.70, smooth = 0.0, l1_reg = 0.0;
    bool use_pst = false, antisym_w2 = false, use_mse = false, use_crelu = false, phase_buckets = false;
    int bucket_t1 = 14, bucket_t2 = 26;
    std::string outdir = "nets_tt_v2";
    for (int i = 1; i < argc; i++) {
        std::string a = argv[i];
        if (a == "--data") { while (i + 1 < argc && argv[i + 1][0] != '-') dirs.push_back(argv[++i]); }
        else if (a == "--H") H = atoi(argv[++i]);
        else if (a == "--out") outdir = argv[++i];
        else if (a == "--epochs") epochs = atoi(argv[++i]);
        else if (a == "--min-depth") min_depth = atoi(argv[++i]);
        else if (a == "--time-cap") time_cap = atoi(argv[++i]);
        else if (a == "--lambda") lambda = atof(argv[++i]);
        else if (a == "--qat-q") qat_q = atoi(argv[++i]);
        else if (a == "--qat-start") qat_start = atoi(argv[++i]);
        else if (a == "--wmax") wmax = atoi(argv[++i]);
        else if (a == "--export-q") export_q = atoi(argv[++i]);
        else if (a == "--smooth") smooth = atof(argv[++i]);
        else if (a == "--l1") l1_reg = atof(argv[++i]);
        else if (a == "--pst") use_pst = true;
        else if (a == "--antisym-w2") antisym_w2 = true;
        else if (a == "--mse") use_mse = true;
        else if (a == "--bce") use_mse = false;
        else if (a == "--buckets") buckets = atoi(argv[++i]);
        else if (a == "--eg5-mult") eg5_mult = atoi(argv[++i]);
        else if (a == "--batch-size") batch_size = atoi(argv[++i]);
        else if (a == "--crelu") use_crelu = true;
        else if (a == "--phase-buckets") phase_buckets = true;
        else if (a == "--bucket-t1") bucket_t1 = atoi(argv[++i]);
        else if (a == "--bucket-t2") bucket_t2 = atoi(argv[++i]);
    }
    if (qat_start < 0) qat_start = std::max(1, epochs / 3);
    int wmin = -wmax - (wmax == 42 ? 1 : 0);
    auto t0 = std::chrono::steady_clock::now();
    auto elapsed = [&]() {
        return std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    };

    std::unordered_map<std::string, size_t> seen;
    std::vector<Rec> order;
    long long raw = 0, filtered = 0, dup = 0;
    char buf[8192];
    for (auto& dir : dirs) {
        for (auto& path : list_parts(dir)) {
            FILE* fh = fopen(path.c_str(), "r");
            if (!fh) continue;
            while (fgets(buf, sizeof(buf), fh)) {
                char* p1 = strchr(buf, '|'); if (!p1) continue;
                char* p2 = strchr(p1 + 1, '|'); if (!p2) continue;
                char* p3 = strchr(p2 + 1, '|'); if (!p3) continue;
                char* p4 = strchr(p3 + 1, '|'); if (!p4) continue;
                char* p5 = strchr(p4 + 1, '|'); if (!p5) continue;
                raw++;
                long long gi = atoll(buf);
                std::string pos(p1 + 1, p2);
                int score = atoi(p3 + 1);
                int depth = atoi(p4 + 1);
                char result = p5[1];
                if (depth < min_depth) { filtered++; continue; }
                int quiet = (pos.size() > 35) ? atoi(pos.c_str() + 35) : 0;
                if (quiet > 19) { filtered++; continue; }
                if (score > 1500) score = 1500;
                if (score < -1500) score = -1500;
                auto it = seen.find(pos);
                if (it != seen.end()) {
                    dup++;
                    Rec& old = order[it->second];
                    if (depth > old.depth) { old.score = score; old.depth = depth; }
                    continue;
                }
                int side = (pos.size() > 33 && pos[33] == 'b') ? 0 : 1;
                double R = (result == 'd') ? 0.5 : (((result == 'b') == (side == 0)) ? 1.0 : 0.0);
                seen[pos] = order.size();
                order.push_back({gi, pos, score, R, depth});
            }
            fclose(fh);
        }
    }
    printf("curate: raw=%lld filtered=%lld dup=%lld kept=%zu\n", raw, filtered, dup, order.size());
    fflush(stdout);

    auto make_sample = [&](const Rec& r) {
        Sample s;
        s.score = r.score; s.R = r.R; s.nfeats = 0;
        memset(s.cnt, 0, sizeof(s.cnt));
        int side = (r.pos.size() > 33 && r.pos[33] == 'b') ? 0 : 1;
        for (int i = 0; i < 32; i++) {
            char ch = r.pos[i];
            if (ch == '.') continue;
            bool king = (ch >= 'A' && ch <= 'Z');
            char lc = king ? ch + 32 : ch;
            bool own = ((lc == 'b') == (side == 0));
            int set_us = (own ? 0 : 2) + (king ? 1 : 0);
            int set_th = (own ? 2 : 0) + (king ? 1 : 0);
            s.cnt[set_us]++;
            int j_us = (side == 0) ? i : 31 - i;
            int j_th = (side == 0) ? 31 - i : i;
            s.feats_us[s.nfeats] = (unsigned char)(set_us * 32 + j_us);
            s.feats_th[s.nfeats] = (unsigned char)(set_th * 32 + j_th);
            s.nfeats++;
        }
        return s;
    };

    std::vector<Sample> train, val;
    train.reserve(order.size());
    val.reserve(order.size() / 9);
    for (auto& r : order) {
        if ((r.gi / 20) % 10 == 9) val.push_back(make_sample(r));
        else train.push_back(make_sample(r));
    }
    printf("train=%zu val=%zu load=%.1fs\n", train.size(), val.size(), elapsed());
    fflush(stdout);
    if (train.empty() || val.empty()) return 1;

    int K = 150; double bestL = 1e100;
    for (int k : {100, 150, 200, 250, 300, 400}) {
        double L = 0;
        for (auto& s : train) { double d = sig(s.score / (double)k) - s.R; L += d * d; }
        L /= train.size();
        if (L < bestL) { bestL = L; K = k; }
    }
    printf("K=%d lambda=%.2f qat_q=%d wmax=%d smooth=%.1e l1=%.1e pst=%d antisym=%d mse=%d buckets=%d crelu=%d\n",
           K, lambda, qat_q, wmax, smooth, l1_reg, (int)use_pst, (int)antisym_w2, (int)use_mse, buckets, (int)use_crelu);
    for (auto& s : train) s.t = lambda * sig(s.score / (double)K) + (1.0 - lambda) * s.R;
    for (auto& s : val) s.t = lambda * sig(s.score / (double)K) + (1.0 - lambda) * s.R;

    double L_mat = 0;
    for (auto& s : val) {
        double p = sig((100 * (s.cnt[0] - s.cnt[2]) + 130 * (s.cnt[1] - s.cnt[3])) / (double)K);
        if (use_mse) { double d = p - s.t; L_mat += d * d; }
        else {
            double pc = std::max(1e-7, std::min(1 - 1e-7, p));
            double tc = std::max(1e-7, std::min(1 - 1e-7, s.t));
            L_mat += -(tc * log(pc) + (1 - tc) * log(1 - pc)) + (tc * log(tc) + (1 - tc) * log(1 - tc));
        }
    }
    L_mat /= val.size();
    printf("L_mat=%.6f\n", L_mat);
    fflush(stdout);

    const int H2 = 2 * H;
    std::mt19937 rng(12345);
    std::uniform_real_distribution<double> U1(-0.08, 0.08), U2(-30, 30);
    std::vector<double> W1(128 * H, 0.0), B1(H, 0.5), P(128, 0.0), W2(3 * H2, 0.0), B2(3, 0.0);
    std::vector<double> tempo(3, 0.0);
    for (int f = 0; f < 128; f++) if (!is_dead(f)) for (int j = 0; j < H; j++) W1[f * H + j] = U1(rng);
    if (use_pst) {
        const double Pinit[4] = {100, 140, -100, -140};
        for (int f = 0; f < 128; f++) if (!is_dead(f)) P[f] = Pinit[f / 32];
    }
    for (int i = 0; i < 3 * H2; i++) W2[i] = U2(rng);
    if (antisym_w2) {
        for (int b = 0; b < 3; b++)
            for (int j = 0; j < H; j++)
                W2[b * H2 + H + j] = -W2[b * H2 + j];
    }

    std::vector<double> mW1(128 * H, 0), vW1(128 * H, 0), mB1(H, 0), vB1(H, 0);
    std::vector<double> mP(128, 0), vP(128, 0);
    std::vector<double> mW2(3 * H2, 0), vW2(3 * H2, 0), mB2(3, 0), vB2(3, 0);
    std::vector<double> mT(3, 0), vT(3, 0);
    long long step = 0;
    const double B1_ = 0.9, B2_ = 0.999, EPS = 1e-8;

    auto adam = [&](std::vector<double>& param, const std::vector<double>& grad,
                    std::vector<double>& m, std::vector<double>& v, double lr, long long t, double inv_n) {
        double bc1 = 1 - pow(B1_, (double)t), bc2 = 1 - pow(B2_, (double)t);
        for (size_t i = 0; i < param.size(); i++) {
            double g = grad[i] * inv_n;
            m[i] = B1_ * m[i] + (1 - B1_) * g;
            v[i] = B2_ * v[i] + (1 - B2_) * g * g;
            param[i] -= lr * (m[i] / bc1) / (sqrt(v[i] / bc2) + EPS);
        }
    };

    std::vector<double> fW1(128 * H, 0.0), fB1(H, 0.0), fP(128, 0.0);
    auto make_fwd = [&](bool do_qat, int Q) {
        if (!do_qat || Q <= 0) {
            fW1 = W1; fB1 = B1; fP = P;
            return;
        }
        double lo = wmin / (double)Q, hi = wmax / (double)Q;
        for (int f = 0; f < 128; f++) {
            if (is_dead(f)) {
                for (int j = 0; j < H; j++) fW1[f * H + j] = 0.0;
                fP[f] = 0.0;
            } else {
                for (int j = 0; j < H; j++) {
                    double v = std::max(lo, std::min(hi, W1[f * H + j]));
                    fW1[f * H + j] = round(v * Q) / (double)Q;
                }
                double pv = std::max(-43.0, std::min(42.0, P[f] / 4.0));
                fP[f] = round(pv) * 4.0;
            }
        }
        for (int j = 0; j < H; j++) fB1[j] = round(B1[j] * Q) / (double)Q;
    };

    auto eval_val = [&](double& out_bce, double& out_mse, double& out_mse_eg5, bool do_qat) {
        make_fwd(do_qat, qat_q);
        double tot_bce = 0, tot_mse = 0, tot_mse_eg5 = 0;
        long long cnt_eg5 = 0;
#pragma omp parallel for reduction(+:tot_bce,tot_mse,tot_mse_eg5,cnt_eg5) schedule(static)
        for (size_t i = 0; i < val.size(); i++) {
            double au[32], at[32];
            for (int j = 0; j < H; j++) au[j] = at[j] = fB1[j];
            double ps = 0;
            for (int k = 0; k < val[i].nfeats; k++) {
                int fu = val[i].feats_us[k] * H;
                int ft = val[i].feats_th[k] * H;
                for (int j = 0; j < H; j++) { au[j] += fW1[fu + j]; at[j] += fW1[ft + j]; }
                if (use_pst) ps += fP[val[i].feats_us[k]];
            }
            int bk = (buckets == 1) ? 0 : (phase_buckets ? (((2 * val[i].nfeats - (val[i].cnt[1] + val[i].cnt[3])) > bucket_t1) + ((2 * val[i].nfeats - (val[i].cnt[1] + val[i].cnt[3])) > bucket_t2)) : ((val[i].nfeats > 8) + (val[i].nfeats > 15)));
            const double* w2 = &W2[bk * H2];
            double z = B2[bk] + (use_pst ? ps : 0.0);
            for (int j = 0; j < H; j++) {
                double cu = au[j] < 0 ? 0 : (au[j] > 1 ? 1 : au[j]);
                double ct = at[j] < 0 ? 0 : (at[j] > 1 ? 1 : at[j]);
                double hu_v = use_crelu ? cu : (cu * cu);
                double ht_v = use_crelu ? ct : (ct * ct);
                if (antisym_w2) z += w2[j] * (hu_v - ht_v) + tempo[bk] * ht_v;
                else z += w2[j] * hu_v + w2[H + j] * ht_v;
            }
            double p = sig(z / K);
            double pc = std::max(1e-7, std::min(1 - 1e-7, p));
            double tc = std::max(1e-7, std::min(1 - 1e-7, val[i].t));
            tot_bce += -(tc * log(pc) + (1 - tc) * log(1 - pc)) + (tc * log(tc) + (1 - tc) * log(1 - tc));
            double d = p - val[i].t;
            tot_mse += d * d;
            if (val[i].nfeats <= 5) { tot_mse_eg5 += d * d; cnt_eg5++; }
        }
        out_bce = tot_bce / val.size();
        out_mse = tot_mse / val.size();
        out_mse_eg5 = cnt_eg5 ? tot_mse_eg5 / cnt_eg5 : 0;
    };

    std::vector<double> bW1, bB1, bP, bW2, bB2, bT;
    double best_val = 1e100, best_mse = 1e100;
    int bad = 0;
    std::vector<int> idx;
    idx.reserve(train.size() * (size_t)eg5_mult);
    for (size_t i = 0; i < train.size(); i++) {
        idx.push_back((int)i);
        if (eg5_mult > 1 && train[i].nfeats <= 5)
            for (int m = 1; m < eg5_mult; m++) idx.push_back((int)i);
    }

    int nt = omp_get_max_threads();
    std::vector<std::vector<double>> tgW1(nt, std::vector<double>(128 * H));
    std::vector<std::vector<double>> tgB1(nt, std::vector<double>(H));
    std::vector<std::vector<double>> tgP(nt, std::vector<double>(128));
    std::vector<std::vector<double>> tgW2(nt, std::vector<double>(3 * H2));
    std::vector<std::vector<double>> tgB2(nt, std::vector<double>(3));
    std::vector<std::vector<double>> tgT(nt, std::vector<double>(3));
    std::vector<double> gW1(128 * H), gB1(H), gP(128), gW2(3 * H2), gB2(3), gT(3);

    std::vector<double> sW1(128 * H, 0), sB1(H, 0), sP(128, 0), sW2(3 * H2, 0), sB2(3, 0), sT(3, 0);
    int swa_n = 0, swa_start = std::max(8, epochs / 2);
    double wclip_lo = (qat_q > 0) ? (wmin / (double)qat_q) : (-43.0 / 32.0);
    double wclip_hi = (qat_q > 0) ? (wmax / (double)qat_q) : (42.0 / 32.0);

    for (int epoch = 1; epoch <= epochs; epoch++) {
        bool do_qat = (qat_q > 0 && epoch >= qat_start);
        double lr_scale = 0.5 * (1 + cos(3.14159265358979 * (epoch - 1) / (double)epochs));
        std::shuffle(idx.begin(), idx.end(), rng);
        for (size_t bs = 0; bs < idx.size(); bs += (size_t)batch_size) {
            size_t bn = std::min<size_t>((size_t)batch_size, idx.size() - bs);
            make_fwd(do_qat, qat_q);
            for (int t = 0; t < nt; t++) {
                std::fill(tgW1[t].begin(), tgW1[t].end(), 0.0);
                std::fill(tgB1[t].begin(), tgB1[t].end(), 0.0);
                if (use_pst) std::fill(tgP[t].begin(), tgP[t].end(), 0.0);
                std::fill(tgW2[t].begin(), tgW2[t].end(), 0.0);
                std::fill(tgB2[t].begin(), tgB2[t].end(), 0.0);
                if (antisym_w2) std::fill(tgT[t].begin(), tgT[t].end(), 0.0);
            }
#pragma omp parallel
            {
                int tid = omp_get_thread_num();
                auto& lw1 = tgW1[tid]; auto& lb1 = tgB1[tid]; auto& lp = tgP[tid];
                auto& lw2 = tgW2[tid]; auto& lb2 = tgB2[tid]; auto& lt = tgT[tid];
#pragma omp for schedule(static)
                for (size_t bi = bs; bi < bs + bn; bi++) {
                    const Sample& s = train[idx[bi]];
                    double au[32], at[32];
                    for (int j = 0; j < H; j++) au[j] = at[j] = fB1[j];
                    double ps = 0;
                    for (int k = 0; k < s.nfeats; k++) {
                        int fu = s.feats_us[k] * H, ft = s.feats_th[k] * H;
                        for (int j = 0; j < H; j++) { au[j] += fW1[fu + j]; at[j] += fW1[ft + j]; }
                        if (use_pst) ps += fP[s.feats_us[k]];
                    }
                    int bk = (buckets == 1) ? 0 : (phase_buckets ? (((2 * s.nfeats - (s.cnt[1] + s.cnt[3])) > bucket_t1) + ((2 * s.nfeats - (s.cnt[1] + s.cnt[3])) > bucket_t2)) : ((s.nfeats > 8) + (s.nfeats > 15)));
                    const double* w2 = &W2[bk * H2];
                    double z = B2[bk] + (use_pst ? ps : 0.0), hu[32], ht[32];
                    for (int j = 0; j < H; j++) {
                        double cu = au[j] < 0 ? 0 : (au[j] > 1 ? 1 : au[j]);
                        double ct = at[j] < 0 ? 0 : (at[j] > 1 ? 1 : at[j]);
                        hu[j] = use_crelu ? cu : (cu * cu);
                        ht[j] = use_crelu ? ct : (ct * ct);
                        if (antisym_w2) z += w2[j] * (hu[j] - ht[j]) + tempo[bk] * ht[j];
                        else z += w2[j] * hu[j] + w2[H + j] * ht[j];
                    }
                    double p_pred = sig(z / K);
                    double dz = use_mse ? (2.0 * (p_pred - s.t) * p_pred * (1.0 - p_pred) / K) : ((p_pred - s.t) / K);
                    lb2[bk] += dz;
                    if (use_pst) {
                        for (int k = 0; k < s.nfeats; k++) lp[s.feats_us[k]] += dz;
                    }
                    double* gw2 = &lw2[bk * H2];
                    for (int j = 0; j < H; j++) {
                        if (antisym_w2) {
                            gw2[j] += dz * (hu[j] - ht[j]);
                            lt[bk] += dz * ht[j];
                        } else {
                            gw2[j] += dz * hu[j];
                            gw2[H + j] += dz * ht[j];
                        }
                        double w2_us = w2[j];
                        double w2_th = antisym_w2 ? (-w2[j] + tempo[bk]) : w2[H + j];
                        if (au[j] > 0 && au[j] < 1) {
                            double gw = dz * w2_us * (use_crelu ? 1.0 : (2.0 * au[j]));
                            lb1[j] += gw;
                            for (int k = 0; k < s.nfeats; k++) lw1[s.feats_us[k] * H + j] += gw;
                        }
                        if (at[j] > 0 && at[j] < 1) {
                            double gw = dz * w2_th * (use_crelu ? 1.0 : (2.0 * at[j]));
                            lb1[j] += gw;
                            for (int k = 0; k < s.nfeats; k++) lw1[s.feats_th[k] * H + j] += gw;
                        }
                    }
                }
            }
            std::fill(gW1.begin(), gW1.end(), 0.0);
            std::fill(gB1.begin(), gB1.end(), 0.0);
            std::fill(gW2.begin(), gW2.end(), 0.0);
            std::fill(gB2.begin(), gB2.end(), 0.0);
            if (use_pst) std::fill(gP.begin(), gP.end(), 0.0);
            if (antisym_w2) std::fill(gT.begin(), gT.end(), 0.0);
            for (int t = 0; t < nt; t++) {
                for (size_t i = 0; i < gW1.size(); i++) gW1[i] += tgW1[t][i];
                for (size_t i = 0; i < gB1.size(); i++) gB1[i] += tgB1[t][i];
                if (use_pst) for (size_t i = 0; i < gP.size(); i++) gP[i] += tgP[t][i];
                for (size_t i = 0; i < gW2.size(); i++) gW2[i] += tgW2[t][i];
                for (size_t i = 0; i < gB2.size(); i++) gB2[i] += tgB2[t][i];
                if (antisym_w2) for (size_t i = 0; i < gT.size(); i++) gT[i] += tgT[t][i];
            }
            if (smooth > 0.0 || l1_reg > 0.0) {
                for (int f = 0; f < 128; f++) {
                    if (is_dead(f)) continue;
                    int f4 = (f >= 4 && !is_dead(f - 4)) ? (f - 4) : -1;
                    int f1 = (f >= 1 && !is_dead(f - 1)) ? (f - 1) : -1;
                    for (int j = 0; j < H; j++) {
                        double p = 0.5 * ((f4 >= 0 ? W1[f4 * H + j] : 0.0) + (f1 >= 0 ? W1[f1 * H + j] : 0.0));
                        double r = W1[f * H + j] - p;
                        double rg = smooth * r + (l1_reg > 0.0 ? l1_reg * (r > 0 ? 1.0 : (r < 0 ? -1.0 : 0.0)) : 0.0);
                        gW1[f * H + j] += bn * rg;
                        if (f4 >= 0) gW1[f4 * H + j] -= 0.5 * bn * rg;
                        if (f1 >= 0) gW1[f1 * H + j] -= 0.5 * bn * rg;
                    }
                }
            }
            step++;
            double inv_n = 1.0 / bn;
            adam(W1, gW1, mW1, vW1, 3e-3 * lr_scale, step, inv_n);
            adam(B1, gB1, mB1, vB1, 3e-3 * lr_scale, step, inv_n);
            if (use_pst) adam(P, gP, mP, vP, 0.5 * lr_scale, step, inv_n);
            adam(W2, gW2, mW2, vW2, 0.5 * lr_scale, step, inv_n);
            adam(B2, gB2, mB2, vB2, 0.5 * lr_scale, step, inv_n);
            if (antisym_w2) adam(tempo, gT, mT, vT, 0.5 * lr_scale, step, inv_n);
            for (int f = 0; f < 128; f++) {
                if (is_dead(f)) {
                    for (int j = 0; j < H; j++) W1[f * H + j] = 0.0;
                    P[f] = 0.0;
                } else {
                    for (int j = 0; j < H; j++)
                        W1[f * H + j] = std::max(wclip_lo, std::min(wclip_hi, W1[f * H + j]));
                    if (use_pst) P[f] = std::max(-43.0 * 4.0, std::min(42.0 * 4.0, P[f]));
                }
            }
        }
        double vl = 0, vm = 0, vm5 = 0;
        eval_val(vl, vm, vm5, do_qat);
        printf("epoch %d val_BCE=%.6f val_MSE=%.6f val_MSE_eg5=%.6f qat=%d t=%.0fs\n", epoch, vl, vm, vm5, (int)do_qat, elapsed());
        fflush(stdout);
        double metric = use_mse ? vm : vl;
        if (metric < best_val && (!qat_q || do_qat)) {
            best_val = metric; best_mse = vm;
            bW1 = W1; bB1 = B1; bP = P; bW2 = W2; bB2 = B2; bT = tempo;
            bad = 0;
        } else if (!qat_q || do_qat) {
            if (++bad >= 15) { printf("early stop\n"); break; }
        }
        if (epoch >= swa_start && (!qat_q || do_qat)) {
            for (size_t i = 0; i < W1.size(); i++) sW1[i] += W1[i];
            for (size_t i = 0; i < B1.size(); i++) sB1[i] += B1[i];
            if (use_pst) for (size_t i = 0; i < P.size(); i++) sP[i] += P[i];
            for (size_t i = 0; i < W2.size(); i++) sW2[i] += W2[i];
            for (size_t i = 0; i < B2.size(); i++) sB2[i] += B2[i];
            if (antisym_w2) for (size_t i = 0; i < tempo.size(); i++) sT[i] += tempo[i];
            swa_n++;
        }
        if (elapsed() > time_cap) { printf("time cap\n"); break; }
    }
    if (bW1.empty()) { bW1 = W1; bB1 = B1; bP = P; bW2 = W2; bB2 = B2; bT = tempo; }

    if (swa_n > 0) {
        auto cW1 = W1, cB1 = B1, cP = P, cW2 = W2, cB2 = B2, cT = tempo;
        for (size_t i = 0; i < W1.size(); i++) W1[i] = sW1[i] / swa_n;
        for (size_t i = 0; i < B1.size(); i++) B1[i] = sB1[i] / swa_n;
        if (use_pst) for (size_t i = 0; i < P.size(); i++) P[i] = sP[i] / swa_n;
        for (size_t i = 0; i < W2.size(); i++) W2[i] = sW2[i] / swa_n;
        for (size_t i = 0; i < B2.size(); i++) B2[i] = sB2[i] / swa_n;
        if (antisym_w2) for (size_t i = 0; i < tempo.size(); i++) tempo[i] = sT[i] / swa_n;
        double sv = 0, sm = 0, sm5 = 0;
        eval_val(sv, sm, sm5, qat_q > 0);
        printf("SWA n=%d val_BCE=%.6f val_MSE=%.6f (best=%.6f)\n", swa_n, sv, sm, best_val);
        double smetric = use_mse ? sm : sv;
        if (smetric < best_val) { best_val = smetric; best_mse = sm; bW1 = W1; bB1 = B1; bP = P; bW2 = W2; bB2 = B2; bT = tempo; }
        W1 = cW1; B1 = cB1; P = cP; W2 = cW2; B2 = cB2; tempo = cT;
    }

    printf("BEST val=%.6f val_MSE=%.6f L_mat=%.6f G4a=%s\n", best_val, best_mse, L_mat, best_val <= 0.90 * L_mat ? "PASS" : "FAIL");
    std::string mk = "mkdir -p " + outdir;
    system(mk.c_str());

    std::vector<int> qs;
    if (export_q > 0) qs.push_back(export_q);
    else if (qat_q > 0) qs.push_back(qat_q);
    else { qs.push_back(64); qs.push_back(32); }

    for (int Q : qs) {
        int qw_min = (Q == 64 && wmax == 42) ? -127 : wmin;
        int qw_max = (Q == 64 && wmax == 42) ? 127 : wmax;
        std::vector<int> W1q(128 * H, 0), B1q(H), Pq(128, 0), W2q(3 * H2), B2q(3);
        for (int f = 0; f < 128; f++) {
            if (is_dead(f)) continue;
            for (int j = 0; j < H; j++)
                W1q[f * H + j] = std::max(qw_min, std::min(qw_max, (int)lround(bW1[f * H + j] * Q)));
            if (use_pst) Pq[f] = std::max(-43, std::min(42, (int)lround(bP[f] / 4.0)));
        }
        for (int j = 0; j < H; j++) B1q[j] = (int)lround(bB1[j] * Q);
        for (int b = 0; b < 3; b++) {
            for (int j = 0; j < H; j++) {
                W2q[b * H2 + j] = (int)lround(bW2[b * H2 + j]);
                if (antisym_w2) W2q[b * H2 + H + j] = -W2q[b * H2 + j] + (int)lround(bT[b]);
                else W2q[b * H2 + H + j] = (int)lround(bW2[b * H2 + H + j]);
            }
            B2q[b] = (int)lround(bB2[b]);
        }

        double tot_bce = 0, tot_mse = 0;
#pragma omp parallel for reduction(+:tot_bce,tot_mse) schedule(static)
        for (size_t i = 0; i < val.size(); i++) {
            int au[32], at[32];
            for (int j = 0; j < H; j++) au[j] = at[j] = B1q[j];
            int ps = 0;
            for (int k = 0; k < val[i].nfeats; k++) {
                int fu = val[i].feats_us[k] * H, ft = val[i].feats_th[k] * H;
                for (int j = 0; j < H; j++) { au[j] += W1q[fu + j]; at[j] += W1q[ft + j]; }
                if (use_pst) ps += Pq[val[i].feats_us[k]];
            }
            int bk = (buckets == 1) ? 0 : (phase_buckets ? (((2 * val[i].nfeats - (val[i].cnt[1] + val[i].cnt[3])) > bucket_t1) + ((2 * val[i].nfeats - (val[i].cnt[1] + val[i].cnt[3])) > bucket_t2)) : ((val[i].nfeats > 8) + (val[i].nfeats > 15)));
            long long z = 0;
            for (int j = 0; j < H; j++) {
                int cu = std::min(std::max(au[j], 0), Q);
                int ct = std::min(std::max(at[j], 0), Q);
                long long hu_q = use_crelu ? cu : ((long long)cu * cu);
                long long ht_q = use_crelu ? ct : ((long long)ct * ct);
                z += (long long)W2q[bk * H2 + j] * hu_q + (long long)W2q[bk * H2 + H + j] * ht_q;
            }
            long long divq = use_crelu ? (long long)Q : ((long long)Q * Q);
            long long zq = py_floordiv(z, divq) + 4LL * ps + B2q[bk];
            double p = sig(zq / (double)K);
            double pc = std::max(1e-7, std::min(1 - 1e-7, p));
            double tc = std::max(1e-7, std::min(1 - 1e-7, val[i].t));
            tot_bce += -(tc * log(pc) + (1 - tc) * log(1 - pc)) + (tc * log(tc) + (1 - tc) * log(1 - tc));
            double d = p - val[i].t;
            tot_mse += d * d;
        }
        double Lq = tot_bce / val.size(), MSEq = tot_mse / val.size();
        double qmetric = use_mse ? MSEq : Lq;
        printf("Q=%d Lq_BCE=%.6f Lq_MSE=%.6f ratio=%.4f G4b=%s\n", Q, Lq, MSEq, qmetric / best_val, qmetric <= 1.03 * best_val ? "PASS" : "FAIL");
        fflush(stdout);

        std::string jpath = outdir + "/H" + std::to_string(H) + "_Q" + std::to_string(Q) + ".json";
        FILE* jf = fopen(jpath.c_str(), "w");
        fprintf(jf, "{\"arch\": \"twotower\", \"H\": %d, \"Q\": %d, \"K\": %d, \"buckets\": %d, \"screlu\": %d, \"pst\": %d, \"antisym_w2\": %d, \"mse\": %d, \"phase_buckets\": %d, \"bt1\": %d, \"bt2\": %d, \"W1q\": [",
                H, Q, K, buckets, use_crelu ? 0 : 1, (int)use_pst, (int)antisym_w2, (int)use_mse, (int)phase_buckets, bucket_t1, bucket_t2);
        for (int f = 0; f < 128; f++) {
            fprintf(jf, f ? ", [" : "[");
            for (int j = 0; j < H; j++) fprintf(jf, j ? ", %d" : "%d", W1q[f * H + j]);
            fprintf(jf, "]");
        }
        fprintf(jf, "], \"B1q\": [");
        for (int j = 0; j < H; j++) fprintf(jf, j ? ", %d" : "%d", B1q[j]);
        fprintf(jf, "], \"Pq\": [");
        if (use_pst) {
            for (int f = 0; f < 128; f++) fprintf(jf, f ? ", %d" : "%d", Pq[f]);
        }
        fprintf(jf, "], \"W2q\": [");
        if (buckets == 1) {
            for (int j = 0; j < H2; j++) fprintf(jf, j ? ", %d" : "%d", W2q[j]);
            fprintf(jf, "], \"B2q\": %d", B2q[0]);
        } else {
            for (int b = 0; b < 3; b++) {
                fprintf(jf, b ? ", [" : "[");
                for (int j = 0; j < H2; j++) fprintf(jf, j ? ", %d" : "%d", W2q[b * H2 + j]);
                fprintf(jf, "]");
            }
            fprintf(jf, "], \"B2q\": [");
            for (int b = 0; b < 3; b++) fprintf(jf, b ? ", %d" : "%d", B2q[b]);
            fprintf(jf, "]");
        }
        fprintf(jf, ", \"float_loss\": %.6f, \"Lq\": %.6f, \"Lq_MSE\": %.6f, \"L_mat\": %.6f}", best_val, Lq, MSEq, L_mat);
        fclose(jf);
    }
    printf("DONE\n");
    return 0;
}
