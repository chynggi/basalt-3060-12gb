// src/models/mistral5/kernels/kernels_parity.cpp - GPU parity of the Mistral 5 kernels (basalt/models/mistral5/kernels.hpp)
// against FP64 host references, the row-independence every kernel promises (a row's bits the same whether it runs alone,
// in a window or in a chunk), and one microbench line each for the kernels a prompt chunk spends its time in:
//   1. the wide residual: read_norm, write_streams; the glue: relu2, latent_combine, mtp_concat
//   2. the DeltaProduct: gdp_conv, gdp_prep and gdp_scan (one call against row by row, bitwise), gdp_gate_norm
//   3. the sparse MQA: kv_store (FP8, int8, NVFP4) and sdsa_attend over the stored rows; idx_prepare, idx_scores, idx_topk
//   4. the vision glue: v_qkv_rope, v_softmax_bf16, v_unfold2, v_swiglu
#include "basalt/models/mistral5/kernels.hpp"

#include "basalt/kernels/native_mmvq.hpp"

#include <cuda_runtime.h>

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <numeric>
#include <random>
#include <string>
#include <vector>

namespace {
using namespace basalt::models::mistral5;

int g_fail = 0;

void expect(bool ok, const char* what) {
    if (!ok) {
        std::printf("FAIL %s\n", what);
        ++g_fail;
    }
}

std::vector<float> rnd(size_t n, float lo, float hi, unsigned seed) {
    std::mt19937 g(seed);
    std::uniform_real_distribution<float> d(lo, hi);
    std::vector<float> v(n);
    for (float& x : v) x = d(g);
    return v;
}

template <class T>
T* dev(const std::vector<T>& h) {
    T* p = nullptr;
    cudaMalloc(&p, std::max<size_t>(h.size() * sizeof(T), 16));
    cudaMemcpy(p, h.data(), h.size() * sizeof(T), cudaMemcpyHostToDevice);
    return p;
}
template <class T>
T* zeros(size_t n) {
    T* p = nullptr;
    cudaMalloc(&p, std::max<size_t>(n * sizeof(T), 16));
    cudaMemset(p, 0, std::max<size_t>(n * sizeof(T), 16));
    return p;
}
template <class T>
std::vector<T> host(const T* p, size_t n) {
    std::vector<T> h(n);
    cudaMemcpy(h.data(), p, n * sizeof(T), cudaMemcpyDeviceToHost);
    return h;
}

// The largest |got - ref| / (|ref| + floor) over the values.
double rel_err(const std::vector<float>& got, const std::vector<double>& ref, double floor) {
    double m = 0;
    for (size_t i = 0; i < ref.size(); ++i) m = std::max(m, std::fabs(got[i] - ref[i]) / (std::fabs(ref[i]) + floor));
    return m;
}

float bf16_round(float x) {
    uint32_t u;
    std::memcpy(&u, &x, 4);
    u = (u + 0x7FFFu + ((u >> 16) & 1u)) & 0xFFFF0000u;
    std::memcpy(&x, &u, 4);
    return x;
}

double sig(double x) { return 1.0 / (1.0 + std::exp(-x)); }

float e4m3(uint8_t c) {
    const int s = c >> 7, e = (c >> 3) & 15, m = c & 7;
    const double v = e == 0 ? m / 8.0 * std::ldexp(1.0, -6) : (1.0 + m / 8.0) * std::ldexp(1.0, e - 7);
    return (float) (s ? -v : v);
}
float bf16(uint16_t b) {
    const uint32_t u = (uint32_t) b << 16;
    float f;
    std::memcpy(&f, &u, 4);
    return f;
}

template <class F>
double time_us(F&& f, int reps = 20) {
    f();
    cudaDeviceSynchronize();
    const auto t0 = std::chrono::steady_clock::now();
    for (int i = 0; i < reps; ++i) f();
    cudaDeviceSynchronize();
    return std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now() - t0).count() / reps;
}

// The stream native_quantize_q8_1 requires (it refuses the default one).
void* q8_stream() {
    static cudaStream_t st = [] {
        cudaStream_t t = nullptr;
        cudaStreamCreate(&t);
        return t;
    }();
    return st;
}

// Whether the fused q8_1 blocks of `rows` x `n_in` values are the bytes native_quantize_q8_1 gives the plain kernel's output.
bool same_q8(const float* d_plain, const void* d_fused, int rows, int n_in) {
    const size_t bytes = basalt::kernels::native_q8_1_bytes(n_in, rows);
    void* d_ref = nullptr;
    cudaMalloc(&d_ref, bytes);
    basalt::kernels::native_quantize_q8_1(d_plain, d_ref, n_in, rows, q8_stream());
    cudaStreamSynchronize((cudaStream_t) q8_stream());
    std::vector<uint8_t> a(bytes), b(bytes);
    cudaMemcpy(a.data(), d_ref, bytes, cudaMemcpyDeviceToHost);
    cudaMemcpy(b.data(), d_fused, bytes, cudaMemcpyDeviceToHost);
    cudaFree(d_ref);
    return a == b;
}

// ---- 1. the wide residual and the glue -------------------------------------------------------------------------------
void test_residual() {
    const int R = 5, W = 3072;
    const float eps = 1e-5f, mf = 0.1f;
    auto st = rnd((size_t) R * kStreams * W, -2, 2, 1), lg = rnd(kStreams, -2, 2, 2), w = rnd(W, 0.5f, 1.5f, 3);
    auto up = rnd((size_t) R * W, -1, 1, 4), wl = rnd(kStreams, -1, 1, 5), rl = rnd(kStreams, -1, 1, 6);
    float *d_st = dev(st), *d_lg = dev(lg), *d_w = dev(w), *d_up = dev(up), *d_wl = dev(wl), *d_rl = dev(rl);
    float* d_out = zeros<float>((size_t) R * W);
    read_norm(d_st, d_lg, d_w, eps, R, W, d_out, nullptr);
    std::vector<double> ref((size_t) R * W);
    for (int r = 0; r < R; ++r) {
        double ss = 0;
        for (int i = 0; i < W; ++i) {
            double v = 0;
            for (int s = 0; s < kStreams; ++s) v += sig(lg[s]) * st[((size_t) r * kStreams + s) * W + i];
            ref[(size_t) r * W + i] = v;
            ss += v * v;
        }
        const double inv = 1.0 / std::sqrt(ss / W + eps);
        for (int i = 0; i < W; ++i) ref[(size_t) r * W + i] *= inv * w[i];
    }
    expect(rel_err(host(d_out, ref.size()), ref, 1e-2) < 1e-4, "read_norm");
    write_streams(d_st, d_up, d_wl, d_rl, mf, R, W, nullptr);
    std::vector<double> rs(st.size());
    for (int r = 0; r < R; ++r)
        for (int s = 0; s < kStreams; ++s)
            for (int i = 0; i < W; ++i) {
                const size_t at = ((size_t) r * kStreams + s) * W + i;
                rs[at] = st[at] * (1 - mf * sig(-rl[s])) + 2 * sig(wl[s]) * up[(size_t) r * W + i];
            }
    expect(rel_err(host(d_st, rs.size()), rs, 1e-2) < 1e-5, "write_streams");

    // Two reads of the same streams in one launch are each the read_norm of its own, bit for bit.
    {
        auto lg2 = rnd(kStreams, -2, 2, 21), w2 = rnd(W, 0.5f, 1.5f, 22);
        float *d_lg2 = dev(lg2), *d_w2 = dev(w2);
        float *ra = zeros<float>((size_t) R * W), *rb = zeros<float>((size_t) R * W);
        float *oa = zeros<float>((size_t) R * W), *ob = zeros<float>((size_t) R * W);
        read_norm(d_st, d_lg, d_w, eps, R, W, ra, nullptr);
        read_norm(d_st, d_lg2, d_w2, eps, R, W, rb, nullptr);
        read_norm2(d_st, d_lg, d_w, oa, d_lg2, d_w2, ob, eps, R, W, nullptr);
        expect(host(oa, (size_t) R * W) == host(ra, (size_t) R * W), "read_norm2 first read is bitwise read_norm");
        expect(host(ob, (size_t) R * W) == host(rb, (size_t) R * W), "read_norm2 second read is bitwise read_norm");
    }
    // a row that is not a multiple of the block's width has every column updated once
    {
        const int Wn = 1000;
        auto sn = rnd((size_t) 3 * kStreams * Wn, -2, 2, 23), un = rnd((size_t) 3 * Wn, -1, 1, 24);
        float *d_sn = dev(sn), *d_un = dev(un);
        write_streams(d_sn, d_un, d_wl, d_rl, mf, 3, Wn, nullptr);
        std::vector<double> rn(sn.size());
        for (int r = 0; r < 3; ++r)
            for (int s = 0; s < kStreams; ++s)
                for (int i = 0; i < Wn; ++i) {
                    const size_t at = ((size_t) r * kStreams + s) * Wn + i;
                    rn[at] = sn[at] * (1 - mf * sig(-rl[s])) + 2 * sig(wl[s]) * un[(size_t) r * Wn + i];
                }
        expect(rel_err(host(d_sn, rn.size()), rn, 1e-2) < 1e-5, "write_streams a row not a multiple of the block");
    }

    // write_streams with an addend is the add followed by the write_streams, bit for bit
    {
        auto ad = rnd((size_t) R * W, -1, 1, 25);
        auto st2 = rnd((size_t) R * kStreams * W, -2, 2, 26);
        float *d_ad = dev(ad), *d_s1 = dev(st2), *d_s2 = dev(st2), *d_sum = zeros<float>((size_t) R * W);
        add(d_ad, d_up, d_sum, (int64_t) R * W, nullptr);
        write_streams(d_s1, d_sum, d_wl, d_rl, mf, R, W, nullptr);
        write_streams(d_s2, d_up, d_wl, d_rl, mf, R, W, nullptr, d_ad);
        expect(host(d_s2, st2.size()) == host(d_s1, st2.size()), "write_streams with an addend is bitwise the add then the write");
    }

    // relu2
    auto x = rnd(4096, -30, 30, 7);
    float *d_x = dev(x), *d_y = zeros<float>(x.size());
    relu2(d_x, d_y, (int64_t) x.size(), 16.f, nullptr);
    std::vector<double> r2(x.size());
    for (size_t i = 0; i < x.size(); ++i) {
        const double v = std::max(16.0 * std::tanh(x[i] / 16.0), 0.0);
        r2[i] = v * v;
    }
    expect(rel_err(host(d_y, r2.size()), r2, 1e-3) < 1e-5, "relu2");

    // relu2_q8_1: blocks whose scale runs over many octaves, and blocks that are all zero (every input negative)
    {
        const int K = 4096, RW = 16;
        auto xw = rnd((size_t) RW * K, -1, 1, 8);
        std::mt19937 g(9);
        for (size_t b = 0; b < xw.size() / 32; ++b) {
            const float scale = std::ldexp(1.0f, (int) (g() % 15) - 12);
            const bool neg = g() % 8 == 0;
            for (int i = 0; i < 32; ++i) xw[b * 32 + i] = (neg ? -std::fabs(xw[b * 32 + i]) : xw[b * 32 + i]) * scale * 40.f;
        }
        float *d_xw = dev(xw), *d_yw = zeros<float>(xw.size());
        void* d_q = nullptr;
        cudaMalloc(&d_q, basalt::kernels::native_q8_1_bytes(K, RW));
        relu2(d_xw, d_yw, (int64_t) xw.size(), 16.f, nullptr);
        for (const int rows : {1, 3, 16}) {
            cudaMemset(d_q, 0, basalt::kernels::native_q8_1_bytes(K, RW));
            relu2_q8_1(d_xw, d_q, rows, K, 16.f, nullptr);
            expect(same_q8(d_yw, d_q, rows, K), "relu2_q8_1 is relu2 then native_quantize_q8_1");
        }
        std::printf("bench relu2 + native_quantize_q8_1, 8 rows x 4096: %.1f us\n", time_us([&] {
                        relu2(d_xw, d_yw, 8 * K, 16.f, q8_stream());
                        basalt::kernels::native_quantize_q8_1(d_yw, d_q, K, 8, q8_stream());
                    }));
        std::printf("bench relu2_q8_1, 8 rows x 4096: %.1f us\n", time_us([&] { relu2_q8_1(d_xw, d_q, 8, K, 16.f, q8_stream()); }));
        cudaFree(d_xw);
        cudaFree(d_yw);
        cudaFree(d_q);
    }

    // latent_combine over k = 10 slots of 768
    const int K = 10, L = 768;
    auto e = rnd((size_t) R * K * L, -1, 1, 8), wr = rnd((size_t) R * K, 0, 1, 9), nm = rnd(L, 0.5f, 1.5f, 10);
    float *d_e = dev(e), *d_wr = dev(wr), *d_nm = dev(nm), *d_lc = zeros<float>((size_t) R * L);
    latent_combine(d_e, d_wr, R, K, L, d_nm, eps, d_lc, nullptr);
    std::vector<double> lc((size_t) R * L);
    for (int r = 0; r < R; ++r) {
        double ss = 0;
        for (int i = 0; i < L; ++i) {
            double v = 0;
            for (int j = 0; j < K; ++j) v += (double) wr[(size_t) r * K + j] * e[((size_t) r * K + j) * L + i];
            lc[(size_t) r * L + i] = v;
            ss += v * v;
        }
        for (int i = 0; i < L; ++i) lc[(size_t) r * L + i] *= nm[i] / std::sqrt(ss / L + eps);
    }
    expect(rel_err(host(d_lc, lc.size()), lc, 1e-2) < 1e-4, "latent_combine");

    // the ends of the kernel's shape: a width that is not a multiple of the block, the most columns and slots, a single
    // slot of a few columns
    for (const auto& [K2, L2] : {std::pair<int, int>{3, 1000}, {16, 1024}, {1, 5}}) {
        auto e2 = rnd((size_t) R * K2 * L2, -1, 1, 11), w2 = rnd((size_t) R * K2, 0, 1, 12), n2 = rnd(L2, 0.5f, 1.5f, 13);
        float *d_e2 = dev(e2), *d_w2 = dev(w2), *d_n2 = dev(n2), *d_o2 = zeros<float>((size_t) R * L2);
        latent_combine(d_e2, d_w2, R, K2, L2, d_n2, eps, d_o2, nullptr);
        std::vector<double> ref((size_t) R * L2);
        for (int r = 0; r < R; ++r) {
            double ss = 0;
            for (int i = 0; i < L2; ++i) {
                double v = 0;
                for (int j = 0; j < K2; ++j) v += (double) w2[(size_t) r * K2 + j] * e2[((size_t) r * K2 + j) * L2 + i];
                ref[(size_t) r * L2 + i] = v;
                ss += v * v;
            }
            for (int i = 0; i < L2; ++i) ref[(size_t) r * L2 + i] *= n2[i] / std::sqrt(ss / L2 + eps);
        }
        expect(rel_err(host(d_o2, ref.size()), ref, 1e-2) < 1e-4, "latent_combine at the ends of its shape");
    }

    // mtp_concat
    auto he = rnd((size_t) R * W, -1, 1, 11), hh = rnd((size_t) R * W, -3, 3, 12);
    float *d_he = dev(he), *d_hh = dev(hh), *d_cat = zeros<float>((size_t) R * 2 * W);
    mtp_concat(d_he, d_hh, d_w, d_w, eps, R, W, d_cat, nullptr);
    std::vector<double> cat((size_t) R * 2 * W);
    for (int r = 0; r < R; ++r) {
        double se = 0, sh = 0;
        for (int i = 0; i < W; ++i) {
            se += (double) he[(size_t) r * W + i] * he[(size_t) r * W + i];
            sh += (double) hh[(size_t) r * W + i] * hh[(size_t) r * W + i];
        }
        for (int i = 0; i < W; ++i) {
            cat[(size_t) r * 2 * W + i] = he[(size_t) r * W + i] / std::sqrt(se / W + eps) * w[i];
            cat[(size_t) r * 2 * W + W + i] = hh[(size_t) r * W + i] / std::sqrt(sh / W + eps) * w[i];
        }
    }
    expect(rel_err(host(d_cat, cat.size()), cat, 1e-2) < 1e-4, "mtp_concat");
    for (void* p : {(void*) d_st, (void*) d_lg, (void*) d_w, (void*) d_up, (void*) d_wl, (void*) d_rl, (void*) d_out,
                    (void*) d_x, (void*) d_y, (void*) d_e, (void*) d_wr, (void*) d_nm, (void*) d_lc, (void*) d_he,
                    (void*) d_hh, (void*) d_cat})
        cudaFree(p);
}

// ---- 2. the DeltaProduct --------------------------------------------------------------------------------------------
void test_gdp() {
    GdpShape s;
    s.heads = 4;   // the release's 24 heads are 24 of these; fewer keep the host reference short
    const int R = 37, C = s.conv_cols(), H = s.heads, N = s.n, ABW = H * (1 + N);
    const int64_t ld = C + 64;
    auto proj = rnd((size_t) R * ld, -1, 1, 21), w = rnd((size_t) C * s.conv, -0.5f, 0.5f, 22);
    auto st0 = rnd((size_t) (s.conv - 1) * C, -1, 1, 23);
    auto ab = rnd((size_t) R * ABW, -2, 2, 24), alog = rnd(H, -1, 1, 25), dtb = rnd(H, -1, 1, 26);
    auto S0 = rnd((size_t) H * kGdpV * kGdpK, -0.2f, 0.2f, 27);
    float *d_proj = dev(proj), *d_w = dev(w), *d_st0 = dev(st0), *d_ab = dev(ab), *d_al = dev(alog), *d_dt = dev(dtb);
    float* d_conv = zeros<float>((size_t) R * C);
    gdp_conv(d_proj, ld, d_w, d_st0, R, s, d_conv, nullptr);
    const auto conv = host(d_conv, (size_t) R * C);
    std::vector<double> cref((size_t) R * C);
    for (int r = 0; r < R; ++r)
        for (int c = 0; c < C; ++c) {
            double a = 0;
            for (int j = 0; j < s.conv; ++j) {
                const int t = r - (s.conv - 1) + j;
                a += (double) w[(size_t) c * s.conv + j] * (t >= 0 ? proj[(size_t) t * ld + c] : st0[(size_t) (s.conv - 1 + t) * C + c]);
            }
            cref[(size_t) r * C + c] = a * sig(a);
        }
    expect(rel_err(conv, cref, 1e-2) < 1e-5, "gdp_conv");

    // gdp_prep: one call over the rows is bitwise the rows one at a time, on the shape above and the release's 24 heads
    for (const int Hp : {H, 24}) {
        GdpShape gs;
        gs.heads = Hp;
        const int Cp = gs.conv_cols(), ABp = Hp * (1 + gs.n);
        auto cv = rnd((size_t) R * Cp, -3, 3, 28), abv = rnd((size_t) R * ABp, -2, 2, 29);
        auto alp = rnd(Hp, -1, 1, 30), dtp = rnd(Hp, -1, 1, 31);
        float *c_all = dev(cv), *c_one = dev(cv), *a_all = dev(abv), *a_one = dev(abv), *d_alp = dev(alp), *d_dtp = dev(dtp);
        gdp_prep(c_all, a_all, ABp, d_alp, d_dtp, R, gs, nullptr);
        for (int r = 0; r < R; ++r)
            gdp_prep(c_one + (size_t) r * Cp, a_one + (size_t) r * ABp, ABp, d_alp, d_dtp, 1, gs, nullptr);
        expect(host(c_all, cv.size()) == host(c_one, cv.size()) && host(a_all, abv.size()) == host(a_one, abv.size()),
               "gdp_prep rows one at a time are bitwise the call");
        for (void* p : {(void*) c_all, (void*) c_one, (void*) a_all, (void*) a_one, (void*) d_alp, (void*) d_dtp}) cudaFree(p);
    }

    // the scan: FP64 reference from the GPU's conv rows
    std::vector<double> S(S0.begin(), S0.end()), oref((size_t) R * H * kGdpV);
    const int qc = H * kGdpK, kc = H * N * kGdpK;
    for (int r = 0; r < R; ++r) {
        const float* cr = conv.data() + (size_t) r * C;
        for (int h = 0; h < H; ++h) {
            const double sp = std::log1p(std::exp((double) ab[(size_t) r * ABW + h] + dtb[h]));
            const double decay = std::exp(-std::exp((double) alog[h]) * sp);
            double* Sh = S.data() + (size_t) h * kGdpV * kGdpK;
            for (int i = 0; i < kGdpV * kGdpK; ++i) Sh[i] *= decay;
            for (int j = 0; j < N; ++j) {
                const float* kr = cr + qc + ((size_t) h * N + j) * kGdpK;
                double kk = 0;
                for (int i = 0; i < kGdpK; ++i) kk += (double) kr[i] * kr[i];
                const double kinv = 1.0 / std::sqrt(kk + 1e-6);
                const double beta = sig(ab[(size_t) r * ABW + H + h * N + j]);
                for (int v = 0; v < kGdpV; ++v) {
                    double sk = 0;
                    for (int i = 0; i < kGdpK; ++i) sk += Sh[v * kGdpK + i] * kr[i] * kinv;
                    const double d = beta * (cr[qc + kc + ((size_t) h * N + j) * kGdpV + v] - sk);
                    for (int i = 0; i < kGdpK; ++i) Sh[v * kGdpK + i] += d * kr[i] * kinv;
                }
            }
            const float* qr = cr + (size_t) h * kGdpK;
            double qq = 0;
            for (int i = 0; i < kGdpK; ++i) qq += (double) qr[i] * qr[i];
            const double qinv = 1.0 / std::sqrt(qq + 1e-6);
            for (int v = 0; v < kGdpV; ++v) {
                double o = 0;
                for (int i = 0; i < kGdpK; ++i) o += Sh[v * kGdpK + i] * qr[i] * qinv;
                oref[((size_t) r * H + h) * kGdpV + v] = o / std::sqrt((double) kGdpK);
            }
        }
    }
    float* d_S = dev(S0);
    float* d_out = zeros<float>((size_t) R * H * kGdpV);
    gdp_prep(d_conv, d_ab, ABW, d_al, d_dt, R, s, nullptr);
    gdp_scan(d_conv, d_ab, ABW, d_S, d_S, R, s, d_out, nullptr);
    const auto out = host(d_out, oref.size());
    expect(rel_err(out, oref, 1e-2) < 1e-3, "gdp_scan output");
    expect(rel_err(host(d_S, S.size()), S, 1e-2) < 1e-3, "gdp_scan state");
    // row by row from the same state: the same bits
    float* d_S1 = dev(S0);
    float* d_o1 = zeros<float>(oref.size());
    for (int r = 0; r < R; ++r)
        gdp_scan(d_conv + (size_t) r * C, d_ab + (size_t) r * ABW, ABW, d_S1, d_S1, 1, s,
                 d_o1 + (size_t) r * H * kGdpV, nullptr);
    expect(host(d_o1, oref.size()) == out, "gdp_scan row by row is bitwise the call");
    expect(host(d_S1, S.size()) == host(d_S, S.size()), "gdp_scan state row by row is bitwise the call");

    // the gated group norm
    auto gate = rnd((size_t) R * ld, -2, 2, 28), gw = rnd((size_t) H * kGdpV, 0.5f, 1.5f, 29);
    float *d_g = dev(gate), *d_gw = dev(gw), *d_y = zeros<float>(oref.size());
    gdp_gate_norm(d_out, d_g, ld, d_gw, 1e-5f, R, s, d_y, nullptr);
    std::vector<double> yref(oref.size());
    for (int r = 0; r < R; ++r)
        for (int h = 0; h < H; ++h) {
            double t[kGdpV], ss = 0;
            for (int v = 0; v < kGdpV; ++v) {
                const double g = gate[(size_t) r * ld + h * kGdpV + v];
                t[v] = out[((size_t) r * H + h) * kGdpV + v] * g * sig(g);
                ss += t[v] * t[v];
            }
            for (int v = 0; v < kGdpV; ++v) yref[((size_t) r * H + h) * kGdpV + v] = t[v] / std::sqrt(ss / kGdpV + 1e-5) * gw[h * kGdpV + v];
        }
    expect(rel_err(host(d_y, yref.size()), yref, 1e-2) < 1e-4, "gdp_gate_norm");

    // gdp_gate_norm_q8_1 against gdp_gate_norm then native_quantize_q8_1, over window and chunk row counts
    {
        const int K = H * kGdpV;
        void* d_q = nullptr;
        cudaMalloc(&d_q, basalt::kernels::native_q8_1_bytes(K, R));
        for (const int rows : {1, 3, 16, R}) {
            gdp_gate_norm(d_out, d_g, ld, d_gw, 1e-5f, rows, s, d_y, nullptr);
            cudaMemset(d_q, 0, basalt::kernels::native_q8_1_bytes(K, R));
            gdp_gate_norm_q8_1(d_out, d_g, ld, d_gw, 1e-5f, rows, s, d_q, nullptr);
            expect(same_q8(d_y, d_q, rows, K), "gdp_gate_norm_q8_1 is gdp_gate_norm then native_quantize_q8_1");
        }
        cudaFree(d_q);
        GdpShape full;
        const int RW = 8, KF = full.heads * kGdpV;
        float *f_x = dev(rnd((size_t) RW * KF, -1, 1, 34)), *f_g = dev(rnd((size_t) RW * KF, -2, 2, 35));
        float *f_w = dev(rnd(KF, 0.5f, 1.5f, 36)), *f_y = zeros<float>((size_t) RW * KF);
        void* f_q = nullptr;
        cudaMalloc(&f_q, basalt::kernels::native_q8_1_bytes(KF, RW));
        std::printf("bench gdp_gate_norm + native_quantize_q8_1, 8 rows x 24 heads: %.1f us\n", time_us([&] {
                        gdp_gate_norm(f_x, f_g, KF, f_w, 1e-5f, RW, full, f_y, q8_stream());
                        basalt::kernels::native_quantize_q8_1(f_y, f_q, KF, RW, q8_stream());
                    }));
        std::printf("bench gdp_gate_norm_q8_1, 8 rows x 24 heads: %.1f us\n",
                    time_us([&] { gdp_gate_norm_q8_1(f_x, f_g, KF, f_w, 1e-5f, RW, full, f_q, q8_stream()); }));
        for (void* p : {(void*) f_x, (void*) f_g, (void*) f_w, (void*) f_y, f_q}) cudaFree(p);
    }

    // microbench: a 2,048-row chunk of the release's 24 heads
    GdpShape full;
    const int RB = 2048, CB = full.conv_cols(), AB = full.heads * (1 + full.n);
    float *b_conv = dev(rnd((size_t) RB * CB, -1, 1, 30)), *b_ab = dev(rnd((size_t) RB * AB, -2, 2, 31));
    float *b_al = dev(rnd(full.heads, -1, 1, 32)), *b_dt = dev(rnd(full.heads, -1, 1, 33));
    float *b_S = zeros<float>((size_t) full.heads * kGdpV * kGdpK), *b_o = zeros<float>((size_t) RB * full.heads * kGdpV);
    gdp_prep(b_conv, b_ab, AB, b_al, b_dt, RB, full, nullptr);
    std::printf("bench gdp_prep 2048 rows x 24 heads: %.0f us\n",
                time_us([&] { gdp_prep(b_conv, b_ab, AB, b_al, b_dt, RB, full, nullptr); }, 5));
    std::printf("bench gdp_scan 2048 rows x 24 heads: %.0f us\n",
                time_us([&] { gdp_scan(b_conv, b_ab, AB, b_S, b_S, RB, full, b_o, nullptr); }, 5));
    for (void* p : {(void*) d_proj, (void*) d_w, (void*) d_st0, (void*) d_ab, (void*) d_al, (void*) d_dt, (void*) d_conv,
                    (void*) d_S, (void*) d_out, (void*) d_S1, (void*) d_o1, (void*) d_g, (void*) d_gw, (void*) d_y,
                    (void*) b_conv, (void*) b_ab, (void*) b_al, (void*) b_dt, (void*) b_S, (void*) b_o})
        cudaFree(p);
}

// ---- 3. the sparse MQA ------------------------------------------------------------------------------------------------
double e2m1(uint8_t c) {
    static constexpr double kMag[8] = {0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0};
    return (c & 8u) ? -kMag[c & 7u] : kMag[c & 7u];
}

void hadamard256(double* v) {
    for (int h = 1; h < kSdsaHeadDim; h <<= 1)
        for (int i = 0; i < kSdsaHeadDim; i += 2 * h)
            for (int j = 0; j < h; ++j) {
                const double a = v[i + j], b = v[i + j + h];
                v[i + j] = a + b;
                v[i + j + h] = a - b;
            }
    for (int i = 0; i < kSdsaHeadDim; ++i) v[i] *= 0.0625;
}

// The value of element i of part (0 key, 1 value) of a host copy of a cache row (rotated space for NVFP4).
double kv_host(const uint8_t* row, int part, int i, KvFmt f) {
    if (f == KvFmt::Nvfp4) {
        const uint8_t b = row[part * (kSdsaHeadDim / 2) + (i >> 1)];
        const uint8_t c = (i & 1) ? (uint8_t) (b >> 4) : (uint8_t) (b & 15u);
        const uint8_t sc = row[kSdsaHeadDim + part * (kSdsaHeadDim / 16) + (i >> 4)];
        return e2m1(c) * (double) e4m3(sc);
    }
    float s;
    std::memcpy(&s, row + 2 * kSdsaHeadDim + 4 * (part * 2 + (i >> 7)), 4);
    const uint8_t c = row[part * 256 + i];
    return (f == KvFmt::Fp8 ? e4m3(c) : (float) (int8_t) c) * (double) s;
}

void test_sdsa(KvFmt fmt) {
    const char* tag = fmt == KvFmt::Nvfp4 ? "nvfp4" : fmt == KvFmt::Fp8 ? "fp8" : "int8";
    const int P = 300, heads = 16, D = kSdsaHeadDim, topk = 64, R = 6;
    const int64_t ld = 2 * D + 32;
    auto kv = rnd((size_t) P * ld, -3, 3, 41);
    std::vector<int32_t> pos(P);
    std::iota(pos.begin(), pos.end(), 0);
    SdsaCache c;
    c.fmt = fmt;
    c.kv = zeros<uint8_t>((size_t) P * kv_row_bytes(fmt));
    c.idx = zeros<uint8_t>((size_t) P * kIdxRowBytes);
    float* d_kv = dev(kv);
    int32_t* d_pos = dev(pos);
    kv_store(d_kv, d_kv + D, ld, d_pos, P, c, nullptr);
    const auto rows = host(c.kv, (size_t) P * kv_row_bytes(fmt));
    double qerr = 0;
    for (int p = 0; p < P; ++p)
        for (int part = 0; part < 2; ++part) {
            double refv[kSdsaHeadDim];
            for (int i = 0; i < D; ++i) refv[i] = kv[(size_t) p * ld + part * D + i];
            if (fmt == KvFmt::Nvfp4) hadamard256(refv);
            for (int i = 0; i < D; ++i)
                qerr = std::max(qerr, std::fabs(kv_host(rows.data() + (size_t) p * kv_row_bytes(fmt), part, i, fmt) - refv[i]));
        }
    std::printf("kv_store %s: max |stored - value| %.4f\n", tag, qerr);
    expect(qerr < (fmt == KvFmt::Nvfp4 ? 1.25 : fmt == KvFmt::Fp8 ? 0.26 : 0.013), "kv_store rounding");

    // rows at the last positions, a selection of every other key for the rows past top_k
    std::vector<int32_t> qpos = {3, 63, 64, 150, 298, 299};
    auto q = rnd((size_t) R * heads * D, -1, 1, 42);
    std::vector<int32_t> sel((size_t) R * topk, 0);
    for (int r = 0; r < R; ++r)
        for (int j = 0; j < topk; ++j) sel[(size_t) r * topk + j] = std::min(j * 2, qpos[r]);
    float* d_q = dev(q);
    int32_t *d_qp = dev(qpos), *d_sel = dev(sel);
    const float scale = 1.0f / 16.0f;
    void* scr = zeros<uint8_t>(attn_scratch_bytes(R, heads, topk, P));
    float* d_o = zeros<float>((size_t) R * heads * D);
    sdsa_attend(d_q, (int64_t) heads * D, d_qp, d_sel, R, heads, topk, scale, c, P, scr, d_o, nullptr);
    const auto o = host(d_o, (size_t) R * heads * D);
    std::vector<double> oref(o.size());
    for (int r = 0; r < R; ++r) {
        std::vector<int> keys;
        if (qpos[r] + 1 > topk) keys.assign(sel.begin() + (size_t) r * topk, sel.begin() + (size_t) (r + 1) * topk);
        else for (int k = 0; k <= qpos[r]; ++k) keys.push_back(k);
        for (int h = 0; h < heads; ++h) {
            double qv[kSdsaHeadDim];
            for (int i = 0; i < D; ++i) qv[i] = q[((size_t) r * heads + h) * D + i];
            if (fmt == KvFmt::Nvfp4) hadamard256(qv);
            for (int i = 0; i < D; ++i) qv[i] = bf16_round((float) qv[i]);
            std::vector<double> sc(keys.size());
            double mx = -1e300;
            for (size_t j = 0; j < keys.size(); ++j) {
                const uint8_t* row = rows.data() + (size_t) keys[j] * kv_row_bytes(fmt);
                double d = 0;
                for (int i = 0; i < D; ++i) d += qv[i] * kv_host(row, 0, i, fmt);
                sc[j] = d * scale;
                mx = std::max(mx, sc[j]);
            }
            double sum = 0;
            for (double& v : sc) sum += (v = std::exp(v - mx));
            double ov[kSdsaHeadDim];
            for (int i = 0; i < D; ++i) {
                double a = 0;
                for (size_t j = 0; j < keys.size(); ++j)
                    a += sc[j] * kv_host(rows.data() + (size_t) keys[j] * kv_row_bytes(fmt), 1, i, fmt);
                ov[i] = a / sum;
            }
            if (fmt == KvFmt::Nvfp4) hadamard256(ov);
            for (int i = 0; i < D; ++i) oref[((size_t) r * heads + h) * D + i] = ov[i];
        }
    }
    // the query rounds to BF16 and each probability x value scale to BF16: a few parts in a thousand of the values' scale
    const double aerr = rel_err(o, oref, 1.0);
    std::printf("sdsa_attend %s: max rel err %.2e\n", tag, aerr);
    expect(aerr < 1e-2, "sdsa_attend accuracy");
    // each row alone: the same bits
    bool same = true;
    for (int r = 0; r < R; ++r) {
        sdsa_attend(d_q + (size_t) r * heads * D, (int64_t) heads * D, d_qp + r, d_sel + (size_t) r * topk, 1, heads, topk,
                    scale, c, P, scr, d_o, nullptr);
        const auto one = host(d_o, (size_t) heads * D);
        same = same && std::equal(one.begin(), one.end(), o.begin() + (size_t) r * heads * D);
    }
    expect(same, "sdsa_attend row alone is bitwise the window");

    // the indexer: keys and queries prepared, scores against FP64 over the stored codes, the top-k of those scores
    if (fmt == KvFmt::Fp8) {
        const int ih = 4, itop = 32;
        auto kw = rnd((size_t) P * (kIdxDim + ih), -2, 2, 43), kn = rnd(kIdxDim, 0.5f, 1.5f, 44), kb = rnd(kIdxDim, -0.1f, 0.1f, 45);
        auto iq = rnd((size_t) P * ih * kIdxDim, -2, 2, 46);
        float *d_kw = dev(kw), *d_kn = dev(kn), *d_kb = dev(kb), *d_iq = dev(iq);
        float *d_qf = zeros<float>((size_t) P * ih * kIdxDim), *d_qw = zeros<float>((size_t) P * ih);
        idx_prepare(d_iq, d_kw, kIdxDim + ih, d_kn, d_kb, 1e-6f, d_pos, P, ih, 0.125f, c, d_qf, d_qw, nullptr);
        const auto irow = host(c.idx, (size_t) P * kIdxRowBytes);
        const auto qf = host(d_qf, (size_t) P * ih * kIdxDim), qw = host(d_qw, (size_t) P * ih);
        const int64_t lds = P;
        float* d_sc = zeros<float>((size_t) P * lds);
        idx_scores(d_qf, d_qw, d_pos, P, ih, itop, c, P, d_sc, lds, nullptr);
        const auto sc = host(d_sc, (size_t) P * lds);
        std::vector<double> sref, sgot;
        for (int r = itop; r < P; r += 17)
            for (int k = 0; k <= r; ++k) {
                const uint8_t* row = irow.data() + (size_t) k * kIdxRowBytes;
                float ks;
                std::memcpy(&ks, row + kIdxDim, 4);
                double s = 0;
                for (int h = 0; h < ih; ++h) {
                    double d = 0;
                    for (int i = 0; i < kIdxDim; ++i) d += (double) qf[((size_t) r * ih + h) * kIdxDim + i] * e4m3(row[i]);
                    s += qw[(size_t) r * ih + h] * std::max(d, 0.0) * ks;
                }
                sref.push_back(s);
                sgot.push_back(sc[(size_t) r * lds + k]);
            }
        expect(rel_err(std::vector<float>(sgot.begin(), sgot.end()), sref, 1e-1) < 1e-4, "idx_scores");
        {   // a row alone: the same bits
            float* d_one = zeros<float>((size_t) lds);
            bool same_s = true;
            for (int r = itop; r < P; r += 37) {
                idx_scores(d_qf + (size_t) r * ih * kIdxDim, d_qw + (size_t) r * ih, d_pos + r, 1, ih, itop, c, P, d_one, lds, nullptr);
                const auto one = host(d_one, (size_t) r + 1);
                same_s = same_s && std::equal(one.begin(), one.end(), sc.begin() + (size_t) r * lds);
            }
            expect(same_s, "idx_scores row alone is bitwise the window");
            cudaFree(d_one);
        }
        int32_t* d_isel = zeros<int32_t>((size_t) P * itop);
        idx_topk(d_sc, lds, d_pos, P, itop, P, d_isel, nullptr, nullptr);
        const auto isel = host(d_isel, (size_t) P * itop);
        bool ok = true;
        for (int r = itop; r < P; ++r) {   // the larger score first, the lower position on a tie, in position order
            std::vector<int> k(r + 1);
            std::iota(k.begin(), k.end(), 0);
            std::stable_sort(k.begin(), k.end(), [&](int a, int b) { return sc[(size_t) r * lds + a] > sc[(size_t) r * lds + b]; });
            k.resize(itop);
            std::sort(k.begin(), k.end());
            ok = ok && std::equal(k.begin(), k.end(), isel.begin() + (size_t) r * itop);
        }
        expect(ok, "idx_topk");
        // Verify decode-specialized idx_scores (rows=1..4) bit-exact against the 64-row reference scores `sc`
        for (int dr = 1; dr <= 4; ++dr) {
            const int r0 = P - dr;   // last `dr` rows (all have pos >= itop)
            float* d_dsc = zeros<float>((size_t) dr * lds);
            idx_scores(d_qf + (size_t) r0 * ih * kIdxDim, d_qw + (size_t) r0 * ih, d_pos + r0, dr, ih, itop, c, P, d_dsc, lds, nullptr);
            const auto dsc = host(d_dsc, (size_t) dr * lds);
            cudaFree(d_dsc);
            double max_diff = 0.0;
            for (int r = 0; r < dr; ++r)
                for (int j = 0; j <= r0 + r; ++j)
                    max_diff = std::max(max_diff, std::fabs((double) dsc[(size_t) r * lds + j] - (double) sc[(size_t) (r0 + r) * lds + j]));
            if (max_diff > 1e-6) {
                std::fprintf(stderr, "idx_scores decode rows=%d mismatch: max_diff=%.3e\n", dr, max_diff);
                std::exit(1);
            }
        }
        std::printf("idx_scores decode rows=1..4: bit-exact ok (0 diff)\n");
        // microbench: 2,048 rows at the end of 16,384 keys
        const int64_t BK = 16384;
        const int BR = 2048;
        SdsaCache bc;
        bc.kv = zeros<uint8_t>((size_t) BK * kv_row_bytes(KvFmt::Fp8));
        bc.idx = zeros<uint8_t>((size_t) BK * kIdxRowBytes);
        std::vector<int32_t> bp(BR);
        for (int r = 0; r < BR; ++r) bp[r] = (int32_t) (BK - BR + r);
        int32_t* d_bp = dev(bp);
        float *b_qf = dev(rnd((size_t) BR * ih * kIdxDim, -1, 1, 47)), *b_qw = dev(rnd((size_t) BR * ih, 0, 1, 48));
        float* b_sc = zeros<float>((size_t) BR * BK);
        int32_t* b_sel = zeros<int32_t>((size_t) BR * 2048);
        float *b_q = dev(rnd((size_t) BR * heads * D, -1, 1, 49)), *b_o = zeros<float>((size_t) BR * heads * D);
        void* b_scr = zeros<uint8_t>(attn_scratch_bytes(BR, heads, 2048, BK));
        std::printf("bench idx_scores 2048 rows x 16384 keys: %.0f us\n",
                    time_us([&] { idx_scores(b_qf, b_qw, d_bp, BR, ih, 2048, bc, BK, b_sc, BK, nullptr); }, 3));
        std::printf("bench idx_topk 2048 rows x 16384 keys: %.0f us\n",
                    time_us([&] { idx_topk(b_sc, BK, d_bp, BR, 2048, BK, b_sel, nullptr, nullptr); }, 3));
        std::printf("bench sdsa_attend 2048 rows x 2048 keys x 16 heads: %.0f us\n",
                    time_us([&] { sdsa_attend(b_q, (int64_t) heads * D, d_bp, b_sel, BR, heads, 2048, scale, bc, BK, b_scr, b_o, nullptr); }, 3));
        {   // a decode window at a long context: its rows are the last positions of 131,072 keys
            const int64_t LK = 131072;
            const int jh = 4;
            SdsaCache lc;
            lc.kv = zeros<uint8_t>((size_t) LK * kv_row_bytes(KvFmt::Fp8));
            lc.idx = zeros<uint8_t>((size_t) LK * kIdxRowBytes);
            for (const int LR : {1, 6, 16}) {
                std::vector<int32_t> lp(LR), ls((size_t) LR * 2048);
                for (int r = 0; r < LR; ++r) lp[r] = (int32_t) (LK - LR + r);
                for (int r = 0; r < LR; ++r)
                    for (int j = 0; j < 2048; ++j) ls[(size_t) r * 2048 + j] = (int32_t) (j * (LK / 2048));
                int32_t *d_lp = dev(lp), *d_ls = dev(ls);
                float *l_qf = dev(rnd((size_t) LR * jh * kIdxDim, -1, 1, 51)), *l_qw = dev(rnd((size_t) LR * jh, 0, 1, 52));
                float* l_sc = dev(rnd((size_t) LR * LK, -1, 1, 53));
                int32_t* l_sel = zeros<int32_t>((size_t) LR * 2048);
                float *l_q = dev(rnd((size_t) LR * heads * D, -1, 1, 54)), *l_o = zeros<float>((size_t) LR * heads * D);
                void* l_scr = zeros<uint8_t>(attn_scratch_bytes(LR, heads, 2048, LK));
                void* l_top = zeros<uint8_t>(idx_topk_scratch_bytes(LR, 2048, LK));
                std::printf("bench decode %2d rows x 131072 keys: idx_scores %.0f us, idx_topk %.0f us, sdsa_attend %.0f us\n", LR,
                            time_us([&] { idx_scores(l_qf, l_qw, d_lp, LR, jh, 2048, lc, LK, l_sc, LK, nullptr); }, 10),
                            time_us([&] { idx_topk(l_sc, LK, d_lp, LR, 2048, LK, l_sel, l_top, nullptr); }, 10),
                            time_us([&] { sdsa_attend(l_q, (int64_t) heads * D, d_lp, d_ls, LR, heads, 2048, scale, lc, LK, l_scr, l_o, nullptr); }, 10));
                for (void* p : {(void*) d_lp, (void*) d_ls, (void*) l_qf, (void*) l_qw, (void*) l_sc, (void*) l_sel, (void*) l_q, (void*) l_o, l_scr, l_top})
                    cudaFree(p);
            }
            cudaFree(lc.kv);
            cudaFree(lc.idx);
        }
        for (void* p : {(void*) d_kw, (void*) d_kn, (void*) d_kb, (void*) d_iq, (void*) d_qf, (void*) d_qw, (void*) d_sc,
                        (void*) d_isel, (void*) bc.kv, (void*) bc.idx, (void*) d_bp, (void*) b_qf, (void*) b_qw,
                        (void*) b_sc, (void*) b_sel, (void*) b_q, (void*) b_o, b_scr})
            cudaFree(p);
    }
    for (void* p : {(void*) c.kv, (void*) c.idx, (void*) d_kv, (void*) d_pos, (void*) d_q, (void*) d_qp, (void*) d_sel, scr,
                    (void*) d_o})
        cudaFree(p);
}

// The top-k of long rows over several blocks: the keys the reference takes, in position order, and the same keys as one block
// a row (`wide` rows fill any card, so those take the whole-row kernel).
void test_topk_split() {
    const int top_k = 2048, wide = 512;
    const int64_t LK = 200000;
    // Prompt scratch is sized for a full pass but reused for the last, possibly much shorter, pass.
    const size_t capacity = idx_topk_scratch_bytes(wide, top_k, LK);
    bool fits = capacity > 0;
    for (int rows = 1; rows < wide; ++rows) fits = fits && idx_topk_scratch_bytes(rows, top_k, LK) <= capacity;
    expect(fits, "idx_topk scratch covers every partial pass");
    if (!fits) return;
    struct Case {
        const char* name;
        int64_t n;
        int kind;
    };
    for (const Case cs : {Case{"random", 200000, 0}, Case{"ties", 150001, 1}, Case{"ties above the rest", 66000, 2},
                          Case{"two chunks", 40000, 0}, Case{"one chunk", 20000, 0}}) {
        auto v = rnd((size_t) LK, -1, 1, 70 + cs.kind);
        if (cs.kind == 1)
            for (auto& x : v) x = std::floor(x * 8.f) / 8.f;
        if (cs.kind == 2)
            for (size_t i = 0; i < v.size(); i += 13) v[i] = 2.f;
        float* d_s = dev(v);
        const std::vector<int32_t> p1(1, (int32_t) (cs.n - 1)), pw(wide, (int32_t) (cs.n - 1));
        int32_t *d_p1 = dev(p1), *d_pw = dev(pw);
        int32_t *d_a = zeros<int32_t>(top_k), *d_b = zeros<int32_t>((size_t) wide * top_k);
        void* scr = zeros<uint8_t>(capacity);
        idx_topk(d_s, 0, d_p1, 1, top_k, LK, d_a, scr, nullptr);
        idx_topk(d_s, 0, d_pw, wide, top_k, LK, d_b, nullptr, nullptr);
        cudaDeviceSynchronize();
        const auto a = host(d_a, (size_t) top_k), b = host(d_b, (size_t) wide * top_k);
        std::vector<int> k((size_t) cs.n);
        std::iota(k.begin(), k.end(), 0);
        std::stable_sort(k.begin(), k.end(), [&](int x, int y) { return v[(size_t) x] > v[(size_t) y]; });
        k.resize(top_k);
        std::sort(k.begin(), k.end());
        bool one = true;
        for (int r = 0; r < wide; ++r) one = one && std::equal(a.begin(), a.end(), b.begin() + (size_t) r * top_k);
        expect(std::equal(k.begin(), k.end(), a.begin()), (std::string("idx_topk over blocks matches the reference: ") + cs.name).c_str());
        expect(one, (std::string("idx_topk over blocks is the whole-row kernel's: ") + cs.name).c_str());
        for (void* p : {(void*) d_s, (void*) d_p1, (void*) d_pw, (void*) d_a, (void*) d_b, scr}) cudaFree(p);
    }
}

// ---- 4. the vision glue ---------------------------------------------------------------------------------------------
// idx_topk against a host reference over row lengths around the block and warp sizes, scores that tie in bulk or all alike,
// rows too short to need a selection (their output stays as it was), and keys past a row's end that a read must not see; once
// as rows a block each and once with the rows' keys split across blocks.
void test_topk_lengths() {
    const int top_k = 64, ld = 70000, LK = 70000;
    auto order = [](float f) {   // the kernel's order of a score
        uint32_t u;
        std::memcpy(&u, &f, 4);
        return (u & 0x80000000u) ? ~u : (u | 0x80000000u);
    };
    const int lens[] = {1, 63, 64, 65, 66, 100, 1023, 1024, 1025, 2047, 2048, 2049, 3071, 4097, 32767, 32768, 32769, 65535, 70000};
    for (const int mode : {0, 1, 2, 3}) {   // 0 random, 1 ties in bulk, 2 all alike, 3 many ties above the rest
        for (const int path : {0, 1}) {    // 0 a block a row, 1 split
            const int rows = path ? 2 : 40;
            std::vector<float> v((size_t) rows * ld);
            const auto rv = rnd(v.size(), -1, 1, 300 + mode);
            for (size_t i = 0; i < v.size(); ++i) {
                v[i] = rv[i];
                if (mode == 1) v[i] = std::floor(rv[i] * 8.f) / 8.f;
                if (mode == 2) v[i] = 0.25f;
                if (mode == 3) v[i] = i % 11 == 0 ? 2.f : std::floor(rv[i] * 4.f) / 4.f;
            }
            std::vector<int32_t> pos(rows);
            for (int r = 0; r < rows; ++r) pos[r] = lens[(r * 5 + mode) % (int) (sizeof lens / sizeof lens[0])] - 1;
            for (int r = 0; r < rows; ++r)   // past the row's end: a score that would win, and one that would tie
                for (int i = pos[r] + 1; i < ld; ++i) v[(size_t) r * ld + i] = (i & 1) ? 1e30f : 0.25f;
            float* d_s = dev(v);
            int32_t* d_p = dev(pos);
            int32_t* d_sel = zeros<int32_t>((size_t) rows * top_k);
            std::vector<int32_t> mark((size_t) rows * top_k, -7);
            cudaMemcpy(d_sel, mark.data(), mark.size() * 4, cudaMemcpyHostToDevice);
            void* scr = zeros<uint8_t>(idx_topk_scratch_bytes(rows, top_k, LK) + 256);
            idx_topk(d_s, ld, d_p, rows, top_k, path ? LK : 33000, d_sel, scr, nullptr);
            cudaDeviceSynchronize();
            const auto got = host(d_sel, (size_t) rows * top_k);
            bool ok = true;
            for (int r = 0; r < rows; ++r) {
                const int n = pos[r] + 1;
                if (!path && n > 33000) continue;   // longer than the call's declared keys
                if (n <= top_k) {
                    for (int j = 0; j < top_k; ++j) ok = ok && got[(size_t) r * top_k + j] == -7;
                    continue;
                }
                std::vector<int> k((size_t) n);
                std::iota(k.begin(), k.end(), 0);
                std::stable_sort(k.begin(), k.end(), [&](int x, int y) { return order(v[(size_t) r * ld + x]) > order(v[(size_t) r * ld + y]); });
                k.resize(top_k);
                std::sort(k.begin(), k.end());
                ok = ok && std::equal(k.begin(), k.end(), got.begin() + (size_t) r * top_k);
            }
            char what[96];
            std::snprintf(what, sizeof what, "idx_topk lengths vs the reference (data %d, %s)", mode, path ? "split" : "a block a row");
            expect(ok, what);
            for (void* q : {(void*) d_s, (void*) d_p, (void*) d_sel, scr}) cudaFree(q);
        }
    }
}


void test_vision() {
    const int gx = 6, gy = 4, rows = gx * gy, heads = 2, hd = 64;
    const float theta = 10000.f;
    auto qkv = rnd((size_t) rows * 3 * heads * hd, -2, 2, 61);
    float* d_qkv = dev(qkv);
    uint16_t *d_q = zeros<uint16_t>((size_t) rows * heads * hd), *d_k = zeros<uint16_t>((size_t) rows * heads * hd),
             *d_v = zeros<uint16_t>((size_t) rows * heads * hd);
    v_qkv_rope(d_qkv, rows, gx, heads, hd, theta, d_q, d_k, d_v, nullptr);
    const auto q = host(d_q, (size_t) rows * heads * hd), v = host(d_v, (size_t) rows * heads * hd);
    // pair i of a head: (2i, 2i + 1); the first half of the pairs turn by the row, the second by the column, frequency
    // theta^(-2m / hd) with m = 2i (first half) or 2(i - half) + 1 (second half)
    double qerr = 0, verr = 0;
    const int half = hd / 4;
    for (int r = 0; r < rows; ++r)
        for (int h = 0; h < heads; ++h)
            for (int i = 0; i < hd / 2; ++i) {
                const int m = i < half ? 2 * i : 2 * (i - half) + 1;
                const double f = std::pow((double) theta, -2.0 * m / hd), a = (i < half ? r / gx : r % gx) * f;
                const double x0 = qkv[(size_t) r * 3 * heads * hd + h * hd + 2 * i], x1 = qkv[(size_t) r * 3 * heads * hd + h * hd + 2 * i + 1];
                const double y0 = x0 * std::cos(a) - x1 * std::sin(a), y1 = x0 * std::sin(a) + x1 * std::cos(a);
                const size_t at = ((size_t) r * heads + h) * hd + 2 * i;
                qerr = std::max({qerr, std::fabs(bf16(q[at]) - y0), std::fabs(bf16(q[at + 1]) - y1)});
                verr = std::max(verr, (double) std::fabs(bf16(v[at]) - qkv[(size_t) r * 3 * heads * hd + 2 * heads * hd + h * hd + 2 * i]));
            }
    expect(qerr < 0.02 && verr < 0.01, "v_qkv_rope");

    auto s = rnd(5 * 77, -8, 8, 62);
    float* d_s = dev(s);
    uint16_t* d_p = zeros<uint16_t>(s.size());
    v_softmax_bf16(d_s, 5, 77, d_p, nullptr);
    const auto p = host(d_p, s.size());
    double perr = 0;
    for (int r = 0; r < 5; ++r) {
        double mx = -1e300, sum = 0;
        for (int i = 0; i < 77; ++i) mx = std::max(mx, (double) s[r * 77 + i]);
        for (int i = 0; i < 77; ++i) sum += std::exp(s[r * 77 + i] - mx);
        for (int i = 0; i < 77; ++i) perr = std::max(perr, std::fabs(bf16(p[r * 77 + i]) - std::exp(s[r * 77 + i] - mx) / sum));
    }
    expect(perr < 4e-3, "v_softmax_bf16");

    // unfold: merged row (y, x) holds, for each channel c, the patches (2y + dy, 2x + dx) at c * 4 + dy * 2 + dx
    const int w = 8;
    std::vector<uint16_t> xin((size_t) rows * w);
    for (size_t i = 0; i < xin.size(); ++i) xin[i] = (uint16_t) i;
    uint16_t* d_x = dev(xin);
    uint16_t* d_u = zeros<uint16_t>(xin.size());
    v_unfold2(d_x, gx, gy, w, d_u, nullptr);
    const auto u = host(d_u, xin.size());
    bool ok = true;
    for (int y = 0; y < gy / 2; ++y)
        for (int x = 0; x < gx / 2; ++x)
            for (int c = 0; c < w; ++c)
                for (int dy = 0; dy < 2; ++dy)
                    for (int dx = 0; dx < 2; ++dx)
                        ok = ok && u[((size_t) y * (gx / 2) + x) * 4 * w + c * 4 + dy * 2 + dx] ==
                                       xin[((size_t) (2 * y + dy) * gx + 2 * x + dx) * w + c];
    expect(ok, "v_unfold2");

    auto gu = rnd(3 * 2 * 40, -4, 4, 63);
    float* d_gu = dev(gu);
    uint16_t* d_h = zeros<uint16_t>(3 * 40);
    v_swiglu(d_gu, 3, 40, d_h, nullptr);
    const auto hh = host(d_h, 3 * 40);
    double herr = 0;
    for (int r = 0; r < 3; ++r)
        for (int i = 0; i < 40; ++i) {
            const double g = gu[r * 80 + i], ref = g * sig(g) * gu[r * 80 + 40 + i];
            herr = std::max(herr, std::fabs(bf16(hh[r * 40 + i]) - ref) / (std::fabs(ref) + 1e-2));
        }
    expect(herr < 8e-3, "v_swiglu");
    for (void* x : {(void*) d_qkv, (void*) d_q, (void*) d_k, (void*) d_v, (void*) d_s, (void*) d_p, (void*) d_x, (void*) d_u,
                    (void*) d_gu, (void*) d_h})
        cudaFree(x);
}


void test_sdsa_direct(KvFmt fmt) {
    const int heads = 16, D = kSdsaHeadDim, NK = 1200, top_k = 1024, R = 64;
    const float scale = 1.0f / std::sqrt((float) D);
    auto kh = rnd((size_t) NK * D, -1, 1, 71), vh = rnd((size_t) NK * D, -1, 1, 72);
    std::vector<float> kv_in((size_t) NK * 2 * D);
    for (int i = 0; i < NK; ++i) {
        std::copy(kh.begin() + (size_t) i * D, kh.begin() + (size_t) (i + 1) * D, kv_in.begin() + (size_t) i * 2 * D);
        std::copy(vh.begin() + (size_t) i * D, vh.begin() + (size_t) (i + 1) * D, kv_in.begin() + (size_t) i * 2 * D + D);
    }
    std::vector<int32_t> kp(NK);
    std::iota(kp.begin(), kp.end(), 0);
    SdsaCache c;
    c.fmt = fmt;
    c.kv = zeros<uint8_t>((size_t) NK * kv_row_bytes(fmt));
    float* d_kvin = dev(kv_in);
    int32_t* d_kp = dev(kp);
    kv_store(d_kvin, d_kvin + D, 2 * D, d_kp, NK, c, nullptr);

    auto qh = rnd((size_t) R * heads * D, -1, 1, 73);
    std::vector<int32_t> pos(R), sel((size_t) R * top_k);
    for (int r = 0; r < R; ++r) {
        pos[r] = NK - R + r;
        for (int j = 0; j < top_k; ++j) sel[(size_t) r * top_k + j] = (j * 7 + r * 3) % (pos[r] + 1);
    }
    float *d_q = dev(qh), *d_out_dir = zeros<float>((size_t) R * heads * D), *d_out_chk = zeros<float>((size_t) R * heads * D);
    int32_t *d_pos = dev(pos), *d_sel = dev(sel);
    void* d_scr = zeros<uint8_t>(attn_scratch_bytes(32, heads, top_k, NK));

    // Direct 1-pass (rows == 64 >= 64)
    sdsa_attend(d_q, (int64_t) heads * D, d_pos, d_sel, R, heads, top_k, scale, c, NK, d_scr, d_out_dir, nullptr);
    // Chunked 2-pass reference (two calls of 32 rows < 64)
    for (int r0 = 0; r0 < R; r0 += 32)
        sdsa_attend(d_q + (size_t) r0 * heads * D, (int64_t) heads * D, d_pos + r0, d_sel + (size_t) r0 * top_k,
                    32, heads, top_k, scale, c, NK, d_scr, d_out_chk + (size_t) r0 * heads * D, nullptr);

    auto o_dir = host(d_out_dir, (size_t) R * heads * D);
    auto o_chk = host(d_out_chk, (size_t) R * heads * D);
    double err = 0;
    for (size_t i = 0; i < o_dir.size(); ++i)
        err = std::max(err, std::fabs((double) o_dir[i] - (double) o_chk[i]));
    const char* tag = fmt == KvFmt::Nvfp4 ? "nvfp4" : fmt == KvFmt::Fp8 ? "fp8" : "int8";
    expect(err < 1e-3, (std::string("sdsa_attend_direct/") + tag + " max=" + std::to_string(err)).c_str());
    for (void* p : {(void*) c.kv, (void*) d_kvin, (void*) d_kp, (void*) d_q, (void*) d_out_dir, (void*) d_out_chk,
                    (void*) d_pos, (void*) d_sel, d_scr})
        cudaFree(p);
}

void test_w4bf16() {
    static constexpr double kE2m1[16] = {
        0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0,
        -0.0, -0.5, -1.0, -1.5, -2.0, -3.0, -4.0, -6.0
    };
    auto decode_mxfp4_row = [](const uint8_t* row, int cols, std::vector<double>& out) {
        out.resize(cols);
        for (int b = 0; b < cols / 32; ++b) {
            const uint8_t* bp = row + b * 17;
            const double sc = bp[0] == 0 ? 0.0 : (double) std::ldexp(1.0, (int) bp[0] - 127);
            for (int j = 0; j < 16; ++j) {
                out[b * 32 + j] = kE2m1[bp[1 + j] & 15] * sc;
                out[b * 32 + 16 + j] = kE2m1[bp[1 + j] >> 4] * sc;
            }
        }
    };
    auto f32_to_bf16 = [](float x) -> uint16_t {
        uint32_t u = 0;
        std::memcpy(&u, &x, 4);
        u += 0x7FFFu + ((u >> 16) & 1u);
        return (uint16_t) (u >> 16);
    };

    // Test varied group sizes including empty expert, 1, 7, 63, 64, 65, 130 (covering single & multi-CTA, partial tails)
    const int NE = 8, LT = 128, F = 256, NTOK = 96;
    const int counts[NE] = {0, 1, 7, 63, 64, 65, 0, 130};
    std::vector<int32_t> bounds(NE + 1, 0);
    for (int e = 0; e < NE; ++e) bounds[e + 1] = bounds[e] + counts[e];
    const int P = bounds[NE];

    std::mt19937 rng(91);
    std::vector<uint16_t> x_bf16((size_t) NTOK * LT);
    auto xf = rnd((size_t) NTOK * LT, -1.5f, 1.5f, 92);
    for (size_t i = 0; i < xf.size(); ++i) x_bf16[i] = f32_to_bf16(xf[i]);

    std::vector<int32_t> ids(P), dst_ids(P);
    for (int i = 0; i < P; ++i) ids[i] = (int32_t) (rng() % NTOK);
    std::iota(dst_ids.begin(), dst_ids.end(), 0);
    std::shuffle(dst_ids.begin(), dst_ids.end(), rng);

    const size_t up_bytes = (size_t) F * (LT / 32) * 17;
    const size_t dn_bytes = (size_t) LT * (F / 32) * 17;
    std::vector<std::vector<uint8_t>> up_h(NE), dn_h(NE);
    std::vector<void*> d_up_blobs(NE, nullptr), d_dn_blobs(NE, nullptr);
    for (int e = 0; e < NE; ++e) {
        up_h[e].resize(up_bytes);
        dn_h[e].resize(dn_bytes);
        for (int r = 0; r < F; ++r) {
            for (int b = 0; b < LT / 32; ++b) {
                uint8_t* bp = up_h[e].data() + ((size_t) r * (LT / 32) + b) * 17;
                bp[0] = (uint8_t) (121 + (rng() % 6));
                for (int j = 0; j < 16; ++j) bp[1 + j] = (uint8_t) (rng() & 0xFF);
            }
        }
        for (int r = 0; r < LT; ++r) {
            for (int b = 0; b < F / 32; ++b) {
                uint8_t* bp = dn_h[e].data() + ((size_t) r * (F / 32) + b) * 17;
                bp[0] = (uint8_t) (118 + (rng() % 5));
                for (int j = 0; j < 16; ++j) bp[1 + j] = (uint8_t) (rng() & 0xFF);
            }
        }
        d_up_blobs[e] = dev(up_h[e]);
        d_dn_blobs[e] = dev(dn_h[e]);
    }
    const void** d_up_ptrs = (const void**) dev(d_up_blobs);
    const void** d_dn_ptrs = (const void**) dev(d_dn_blobs);
    uint16_t* d_x = dev(x_bf16);
    int32_t *d_bounds = dev(bounds), *d_blk = zeros<int32_t>(NE + 1), *d_ids = dev(ids), *d_dst = dev(dst_ids);
    uint16_t* d_h = zeros<uint16_t>((size_t) P * F);
    float* d_out = zeros<float>((size_t) P * LT);

    const float cap = 16.0f;
    w4bf16_plan_blocks(d_bounds, NE, d_blk, nullptr);
    const int nblks = w4bf16_max_blocks(P, NE);

    W4Bf16Args up;
    up.w_ptrs = d_up_ptrs; up.n = NE; up.w_rows = F; up.w_cols = LT;
    up.x_bf16 = d_x; up.bounds = d_bounds; up.blk_off = d_blk; up.blocks = nblks;
    up.ids = d_ids; up.dst_bf16 = d_h; up.ld_dst = F; up.clamp = cap;
    w4bf16_gemm(up, nullptr);

    W4Bf16Args dn;
    dn.w_ptrs = d_dn_ptrs; dn.n = NE; dn.w_rows = LT; dn.w_cols = F;
    dn.x_bf16 = d_h; dn.bounds = d_bounds; dn.blk_off = d_blk; dn.blocks = nblks;
    dn.dst_ids = d_dst; dn.dst_f32 = d_out; dn.ld_dst = LT;
    w4bf16_gemm(dn, nullptr);

    auto got_h = host(d_h, (size_t) P * F);
    auto got_out = host(d_out, (size_t) P * LT);

    double up_err = 0, dn_err = 0;
    std::vector<double> wrow;
    for (int e = 0; e < NE; ++e) {
        for (int p = bounds[e]; p < bounds[e + 1]; ++p) {
            const int tok = ids[p];
            std::vector<double> href(F);
            for (int r = 0; r < F; ++r) {
                decode_mxfp4_row(up_h[e].data() + (size_t) r * (LT / 32) * 17, LT, wrow);
                double acc = 0;
                for (int k = 0; k < LT; ++k) acc += wrow[k] * bf16(x_bf16[(size_t) tok * LT + k]);
                const double v = std::max(cap * std::tanh(acc / cap), 0.0);
                const double ref_h = (double) bf16(f32_to_bf16((float) (v * v)));
                href[r] = bf16(got_h[(size_t) p * F + r]);
                up_err = std::max(up_err, std::fabs(href[r] - ref_h) / (std::fabs(ref_h) + 1e-2));
            }
            const int orow = dst_ids[p];
            for (int r = 0; r < LT; ++r) {
                decode_mxfp4_row(dn_h[e].data() + (size_t) r * (F / 32) * 17, F, wrow);
                double acc = 0;
                for (int k = 0; k < F; ++k) acc += wrow[k] * href[k];
                dn_err = std::max(dn_err, std::fabs((double) got_out[(size_t) orow * LT + r] - acc) / (std::fabs(acc) + 1e-2));
            }
        }
    }
    expect(up_err < 1e-2, ("w4bf16_up_relu2 rel=" + std::to_string(up_err)).c_str());
    expect(dn_err < 5e-3, ("w4bf16_down_scatter rel=" + std::to_string(dn_err)).c_str());

    for (void* q : d_up_blobs) cudaFree(q);
    for (void* q : d_dn_blobs) cudaFree(q);
    for (void* q : {(void*) d_up_ptrs, (void*) d_dn_ptrs, (void*) d_x, (void*) d_bounds, (void*) d_blk,
                    (void*) d_ids, (void*) d_dst, (void*) d_h, (void*) d_out})
        cudaFree(q);

    // Microbench: Mistral 5 real expert geometry (4096x10 / 512 experts, LT=768, F=4096)
    {
        const int BM_NE = 512, BM_R = 8192, BM_K = 10, BM_P = BM_R * BM_K, BM_LT = 768, BM_F = 4096;
        std::vector<int32_t> bb(BM_NE + 1, 0), bi(BM_P), bd(BM_P);
        for (int e = 0; e < BM_NE; ++e) bb[e + 1] = bb[e] + (BM_P / BM_NE);
        for (int i = 0; i < BM_P; ++i) { bi[i] = i % BM_R; bd[i] = i; }
        uint8_t* bu = zeros<uint8_t>((size_t) BM_F * (BM_LT / 32) * 17);
        uint8_t* bn = zeros<uint8_t>((size_t) BM_LT * (BM_F / 32) * 17);
        std::vector<void*> pu(BM_NE, bu), pn(BM_NE, bn);
        const void **dpu = (const void**) dev(pu), **dpn = (const void**) dev(pn);
        uint16_t *bx = zeros<uint16_t>((size_t) BM_R * BM_LT), *bh = zeros<uint16_t>((size_t) BM_P * BM_F);
        float* bo = zeros<float>((size_t) BM_P * BM_LT);
        int32_t *dbb = dev(bb), *dblk = zeros<int32_t>(BM_NE + 1), *dbi = dev(bi), *dbd = dev(bd);
        w4bf16_plan_blocks(dbb, BM_NE, dblk, nullptr);
        const int blks = w4bf16_max_blocks(BM_P, BM_NE);
        W4Bf16Args bup; bup.w_ptrs = dpu; bup.n = BM_NE; bup.w_rows = BM_F; bup.w_cols = BM_LT;
        bup.x_bf16 = bx; bup.bounds = dbb; bup.blk_off = dblk; bup.blocks = blks;
        bup.ids = dbi; bup.dst_bf16 = bh; bup.ld_dst = BM_F; bup.clamp = 16.0f;
        W4Bf16Args bdn; bdn.w_ptrs = dpn; bdn.n = BM_NE; bdn.w_rows = BM_LT; bdn.w_cols = BM_F;
        bdn.x_bf16 = bh; bdn.bounds = dbb; bdn.blk_off = dblk; bdn.blocks = blks;
        bdn.dst_ids = dbd; bdn.dst_f32 = bo; bdn.ld_dst = BM_LT;
        const double flops = 2.0 * (double) BM_P * BM_F * BM_LT;
        const double us_up = time_us([&] { w4bf16_gemm(bup, nullptr); }, 3);
        const double us_dn = time_us([&] { w4bf16_gemm(bdn, nullptr); }, 3);
        std::printf("bench w4bf16 (8K x 10 / 512): up %.1f ms (%.1f TOP/s)  dn %.1f ms (%.1f TOP/s)\n",
                    us_up / 1e3, flops / us_up / 1e6, us_dn / 1e3, flops / us_dn / 1e6);
        for (void* q : {(void*) bu, (void*) bn, (void*) dpu, (void*) dpn, (void*) bx, (void*) bh,
                        (void*) bo, (void*) dbb, (void*) dblk, (void*) dbi, (void*) dbd})
            cudaFree(q);
    }
}

}  // namespace

int main() {
    int n = 0;
    if (cudaGetDeviceCount(&n) != cudaSuccess || n == 0) {
        std::printf("mistral5_kernels_parity: no GPU\n");
        return 1;
    }
    try {
        test_residual();
        test_gdp();
        test_sdsa(KvFmt::Fp8);
        test_sdsa(KvFmt::Int8);
        test_sdsa(KvFmt::Nvfp4);
        test_sdsa_direct(KvFmt::Fp8);
        test_sdsa_direct(KvFmt::Int8);
        test_sdsa_direct(KvFmt::Nvfp4);
        test_w4bf16();
        test_topk_split();
        test_topk_lengths();
        test_vision();
    } catch (const std::exception& e) {
        std::printf("FAIL %s\n", e.what());
        return 1;
    }
    if (const cudaError_t e = cudaDeviceSynchronize(); e != cudaSuccess) {
        std::printf("FAIL %s\n", cudaGetErrorString(e));
        return 1;
    }
    std::printf(g_fail ? "mistral5_kernels_parity: %d failed\n" : "mistral5_kernels_parity: all passed\n", g_fail);
    return g_fail ? 1 : 0;
}
