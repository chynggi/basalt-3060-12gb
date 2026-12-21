// include/basalt/kernels/narrow_bf16.cuh - FP8 E4M3 and FP4 E2M1 codes as bf16x2 for a kernel's mma operands.  Device
// code only (no kernel): include from a .cu.
#pragma once

#include <cuda_bf16.h>
#include <cuda_fp8.h>
#include <cuda_runtime.h>
#include <cstdint>

#if defined(__CUDA_ARCH__) && __CUDA_ARCH__ >= 1000 && defined(__CUDACC_VER_MAJOR__) && \
    (__CUDACC_VER_MAJOR__ > 13 || (__CUDACC_VER_MAJOR__ == 13 && __CUDACC_VER_MINOR__ >= 2))
#define BASALT_CVT_BF16X2_NARROW 1
#else
#define BASALT_CVT_BF16X2_NARROW 0
#endif

namespace basalt::kernels {

/// f16x2 as bf16x2, for values bf16 holds exactly (each half through f32)
__device__ __forceinline__ unsigned f16x2_bf16x2(unsigned f) {
    unsigned h;
    asm("{\n"
        ".reg .f16 l, u;\n"
        ".reg .f32 a, b;\n"
        "mov.b32 {l, u}, %1;\n"
        "cvt.f32.f16 a, l;\n"
        "cvt.f32.f16 b, u;\n"
        "cvt.rn.bf16x2.f32 %0, b, a;\n"
        "}\n"
        : "=r"(h)
        : "r"(f));
    return h;
}

/// Exact E2M1 (4-bit FP4) to IEEE FP16 bit pattern.
__device__ __forceinline__ uint16_t e2m1_to_f16_bits(unsigned code) {
    constexpr uint16_t kMag[8] = {0x0000u, 0x3800u, 0x3c00u, 0x3e00u, 0x4000u, 0x4200u, 0x4400u, 0x4600u};
    return (uint16_t) (((code & 8u) << 12) | kMag[code & 7u]);
}

/// Multiply two packed bf16x2 values (hardware mul.rn.bf16x2 on sm_90+, f32 fallback on sm_86/sm_89).
__device__ __forceinline__ unsigned mul_bf16x2(unsigned a, unsigned b) {
#if defined(__CUDA_ARCH__) && __CUDA_ARCH__ >= 900
    unsigned h;
    asm("mul.rn.bf16x2 %0, %1, %2;" : "=r"(h) : "r"(a), "r"(b));
    return h;
#else
    const float a0 = __uint_as_float((a & 0xFFFFu) << 16);
    const float a1 = __uint_as_float(a & 0xFFFF0000u);
    const float b0 = __uint_as_float((b & 0xFFFFu) << 16);
    const float b1 = __uint_as_float(b & 0xFFFF0000u);
    unsigned h;
    asm("cvt.rn.bf16x2.f32 %0, %1, %2;" : "=r"(h) : "f"(a1 * b1), "f"(a0 * b0));
    return h;
#endif
}

/// two E4M3 bytes (the low 16 bits of x, the low byte the lower half) as bf16x2 through f16x2
__device__ __forceinline__ unsigned e4m3_to_bf16_bits(unsigned b) {
    const unsigned s = (b & 0x80u) << 8;
    const unsigned v = b & 0x7Fu;
    const unsigned norm = (v << 4) + 0x3C00u;
    const unsigned sub_hi = __byte_perm(0x3B3B3B00u, 0x3C3C3C3Cu, v & 7u) & 0xFFu;
    const unsigned sub_lo = __byte_perm(0xC0800000u, 0x60402000u, v & 7u) & 0xFFu;
    const unsigned sub = (sub_hi << 8) | sub_lo;
    return s | ((v == 0x7Fu) ? 0x7FC0u : ((v < 8u) ? sub : norm));
}

__device__ __forceinline__ unsigned e4m3x2_bf16x2_via_f16(unsigned x) {
#if defined(__CUDA_ARCH__) && __CUDA_ARCH__ >= 890
    unsigned f;
    const unsigned short v = (unsigned short) x;
    asm("cvt.rn.f16x2.e4m3x2 %0, %1;" : "=r"(f) : "h"(v));
    return f16x2_bf16x2(f);
#else
    return e4m3_to_bf16_bits(x & 0xFFu) | (e4m3_to_bf16_bits((x >> 8) & 0xFFu) << 16);
#endif
}

/// the four bytes of w, each two E2M1 codes (the low nibble the lower half), as bf16x2 through f16x2
__device__ __forceinline__ void e2m1x8_bf16x2_via_f16(unsigned w, unsigned (&h)[4]) {
#if defined(__CUDA_ARCH__) && __CUDA_ARCH__ >= 1000
    unsigned f[4];
    asm("{\n"
        ".reg .b8 b0, b1, b2, b3;\n"
        "mov.b32 {b0, b1, b2, b3}, %4;\n"
        "cvt.rn.f16x2.e2m1x2 %0, b0;\n"
        "cvt.rn.f16x2.e2m1x2 %1, b1;\n"
        "cvt.rn.f16x2.e2m1x2 %2, b2;\n"
        "cvt.rn.f16x2.e2m1x2 %3, b3;\n"
        "}\n"
        : "=r"(f[0]), "=r"(f[1]), "=r"(f[2]), "=r"(f[3])
        : "r"(w));
#pragma unroll
    for (int i = 0; i < 4; ++i) h[i] = f16x2_bf16x2(f[i]);
#else
    // Register-only PRMT LUT directly to exact IEEE BF16 (0 ld.local stack spill):
    // magnitudes {0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0} =
    // hi: {0x00, 0x3F, 0x3F, 0x3F, 0x40, 0x40, 0x40, 0x40}, lo: {0x00, 0x00, 0x80, 0xC0, 0x00, 0x40, 0x80, 0xC0}.
    const unsigned sel_lo = (w & 0x7u) | ((w >> 4) & 0x70u) | ((w >> 8) & 0x700u) | ((w >> 12) & 0x7000u);
    const unsigned sel_hi = ((w >> 4) & 0x7u) | ((w >> 8) & 0x70u) | ((w >> 12) & 0x700u) | ((w >> 16) & 0x7000u);
    const unsigned lo_hi = __byte_perm(0x3F3F3F00u, 0x40404040u, sel_lo) | ((w & 0x08080808u) << 4);
    const unsigned lo_lo = __byte_perm(0xC0800000u, 0xC0804000u, sel_lo);
    const unsigned hi_hi = __byte_perm(0x3F3F3F00u, 0x40404040u, sel_hi) | (w & 0x80808080u);
    const unsigned hi_lo = __byte_perm(0xC0800000u, 0xC0804000u, sel_hi);
    const unsigned lo01 = __byte_perm(lo_lo, lo_hi, 0x5140u);
    const unsigned lo23 = __byte_perm(lo_lo, lo_hi, 0x7362u);
    const unsigned hi01 = __byte_perm(hi_lo, hi_hi, 0x5140u);
    const unsigned hi23 = __byte_perm(hi_lo, hi_hi, 0x7362u);
    h[0] = __byte_perm(lo01, hi01, 0x5410u);
    h[1] = __byte_perm(lo01, hi01, 0x7632u);
    h[2] = __byte_perm(lo23, hi23, 0x5410u);
    h[3] = __byte_perm(lo23, hi23, 0x7632u);
#endif
}

/// two E4M3 bytes (the low 16 bits of x, the low byte the lower half) as bf16x2 (exact)
__device__ __forceinline__ unsigned e4m3x2_bf16x2(unsigned x) {
#if BASALT_CVT_BF16X2_NARROW
    unsigned h;
    const unsigned short v = (unsigned short) x;
    asm("cvt.rn.bf16x2.e4m3x2 %0, %1;" : "=r"(h) : "h"(v));
    return h;
#else
    return e4m3x2_bf16x2_via_f16(x);
#endif
}

/// the four bytes of w, each two E2M1 codes (the low nibble the lower half), as bf16x2 times the bf16x2 scale sc
__device__ __forceinline__ void e2m1x8_bf16x2_scaled(unsigned w, unsigned sc, unsigned (&h)[4]) {
#if BASALT_CVT_BF16X2_NARROW
    asm("{\n"
        ".reg .b8 b0, b1, b2, b3;\n"
        ".reg .b32 t0, t1, t2, t3;\n"
        "mov.b32 {b0, b1, b2, b3}, %4;\n"
        "cvt.rn.bf16x2.e2m1x2 t0, b0;\n"
        "cvt.rn.bf16x2.e2m1x2 t1, b1;\n"
        "cvt.rn.bf16x2.e2m1x2 t2, b2;\n"
        "cvt.rn.bf16x2.e2m1x2 t3, b3;\n"
        "mul.rn.bf16x2 %0, t0, %5;\n"
        "mul.rn.bf16x2 %1, t1, %5;\n"
        "mul.rn.bf16x2 %2, t2, %5;\n"
        "mul.rn.bf16x2 %3, t3, %5;\n"
        "}\n"
        : "=r"(h[0]), "=r"(h[1]), "=r"(h[2]), "=r"(h[3])
        : "r"(w), "r"(sc));
#else
#if defined(__CUDA_ARCH__) && __CUDA_ARCH__ < 900
    // Register-only PRMT LUT -> direct FP32 scale multiply -> cvt.rn.bf16x2.f32
    // Avoids the 4 repack PRMTs and 4x redundant scale unpacks of mul_bf16x2.
    const unsigned sel_lo = (w & 0x7u) | ((w >> 4) & 0x70u) | ((w >> 8) & 0x700u) | ((w >> 12) & 0x7000u);
    const unsigned sel_hi = ((w >> 4) & 0x7u) | ((w >> 8) & 0x70u) | ((w >> 12) & 0x700u) | ((w >> 16) & 0x7000u);
    const unsigned lo_hi = __byte_perm(0x3F3F3F00u, 0x40404040u, sel_lo) | ((w & 0x08080808u) << 4);
    const unsigned lo_lo = __byte_perm(0xC0800000u, 0xC0804000u, sel_lo);
    const unsigned hi_hi = __byte_perm(0x3F3F3F00u, 0x40404040u, sel_hi) | (w & 0x80808080u);
    const unsigned hi_lo = __byte_perm(0xC0800000u, 0xC0804000u, sel_hi);
    const unsigned lo01 = __byte_perm(lo_lo, lo_hi, 0x5140u);
    const unsigned lo23 = __byte_perm(lo_lo, lo_hi, 0x7362u);
    const unsigned hi01 = __byte_perm(hi_lo, hi_hi, 0x5140u);
    const unsigned hi23 = __byte_perm(hi_lo, hi_hi, 0x7362u);
    const float s0 = __uint_as_float((sc & 0xFFFFu) << 16);
    const float s1 = __uint_as_float(sc & 0xFFFF0000u);
    asm("cvt.rn.bf16x2.f32 %0, %1, %2;" : "=r"(h[0]) : "f"(__uint_as_float((hi01 & 0xFFFFu) << 16) * s1), "f"(__uint_as_float((lo01 & 0xFFFFu) << 16) * s0));
    asm("cvt.rn.bf16x2.f32 %0, %1, %2;" : "=r"(h[1]) : "f"(__uint_as_float(hi01 & 0xFFFF0000u) * s1), "f"(__uint_as_float(lo01 & 0xFFFF0000u) * s0));
    asm("cvt.rn.bf16x2.f32 %0, %1, %2;" : "=r"(h[2]) : "f"(__uint_as_float((hi23 & 0xFFFFu) << 16) * s1), "f"(__uint_as_float((lo23 & 0xFFFFu) << 16) * s0));
    asm("cvt.rn.bf16x2.f32 %0, %1, %2;" : "=r"(h[3]) : "f"(__uint_as_float(hi23 & 0xFFFF0000u) * s1), "f"(__uint_as_float(lo23 & 0xFFFF0000u) * s0));
#else
    unsigned t[4];
    e2m1x8_bf16x2_via_f16(w, t);
#pragma unroll
    for (int i = 0; i < 4; ++i) h[i] = mul_bf16x2(t[i], sc);
#endif
#endif
}

}  // namespace basalt::kernels
