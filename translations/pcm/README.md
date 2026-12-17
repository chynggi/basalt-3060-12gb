# Basalt 3060 12GB

> One ready-to-use MIT fork of Basalt engine for one NVIDIA RTX 3060 12GB (Ampere, sm_86) wit 32GB RAM. Wit MTP (spec 2) e de run 83.6 tok/s (struct) / 56.1 tok/s (conv) on Windows; 0% de come from SSD.

**Result we measure** — Engine timing from basalt-bench, --spec 0 / --spec 2 (MTP), kv int8, n=1 per test.

| test | tok/s | note |
| --- | ---: | --- |
| conv (MTP spec 2) | 56.1 | 1,053 tokens, 75.6% accept |
| struct (MTP spec 2) | 83.6 | 7,230 tokens, 87.6% accept |
| prose (MTP spec 2) | 61.3 | 1,200 tokens, 70.9% accept |
| conv (baseline spec 0) | 43.9 | 1,048 tokens |
| prefill 4096 | 1,177 / 1,093 | engine / wall |
| prefill 16384 | 2,183 / 2,005 | engine / wall |
| Linux conv (MTP spec 3) | 64 | second host, CUDA 13.5, n=1 |
| Linux struct (MTP spec 3) | 93 | same host |
| Linux prose (MTP spec 3) | 63 | same host |
| Linux struct (MTP spec 8) | 117 | structured-output peak |
| Linux prefill 16384 | 2,632 | engine, spec 3 |

## Wetin dis be

- Di sm_86 port come from giocom/basalt-3060X2 (branch sm86-rtx3060, commit 6b354c3), wey dem test am for 2x RTX 3060 + 125GB RAM.
- Dis fork add MSVC build script for Windows, one-card configs, Qwen4 GGUF converter, and di numbers we measure.
- Engine 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, MIT license. No model weights dey inside.

## Wetin you need

- Windows 10/11 x64 and NVIDIA driver wey support CUDA 13 (we test: 616.92).
- CUDA 13 runtime DLL cublas64_13.dll and cublasLt64_13.dll, plus VC++ 2015-2022 x64 runtime.
- 32GB RAM na di minimum we test for Qwen4-35B-A3B Q4 wit dis fork.

## Known limit

- 32K prefill fit hit di engine RAM guard for 32GB; 16K stable. Reduce --ram-reserve-mib or use --mmap-experts.
- Xeon E5 v3 no get AVX-512: di CPU expert pool de run AVX2 and e slower pass di 2x3060 reference.
- Di base pack no get MTP drafter; di ready MTP pack dey Hugging Face, and di conversion recipe dey docs.

## Links

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64-r2)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*English na di correct version of dis page.*
