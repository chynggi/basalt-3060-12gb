# Basalt 3060 12GB

> Isang handa-na-gamitin na MIT fork ng Basalt engine para sa isang NVIDIA RTX 3060 12GB (Ampere, sm_86) na may 32GB RAM. Sa MTP (spec 2) umaabot ito sa 83.6 tok/s (struct) / 56.1 tok/s (conv) sa Windows; 0% ang binabasa mula sa SSD.

**Sinukat na resulta** — Mga timing ng engine mula sa basalt-bench, --spec 0 / --spec 2 (MTP), kv int8, n=1 bawat test.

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

## Ano ito

- Ang sm_86 port ay galing sa giocom/basalt-3060X2 (branch sm86-rtx3060, commit 6b354c3), kung saan sinubukan ito sa 2x RTX 3060 + 125GB RAM.
- Nagdadagdag ang fork na ito ng MSVC build script para sa Windows, mga config na isang card, Qwen4 GGUF converter, at mga numerong sinukat.
- Engine 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, MIT license. Walang kasamang model weights.

## Mga kinakailangan

- Windows 10/11 x64 at NVIDIA driver na sumusuporta sa CUDA 13 (sinubukan: 616.92).
- CUDA 13 runtime DLLs na cublas64_13.dll at cublasLt64_13.dll, kasama ang VC++ 2015-2022 x64 runtime.
- Ang 32GB RAM ang sinubukang pinakamababa para sa Qwen4-35B-A3B Q4 kasama ang fork na ito.

## Mga kilalang limitasyon

- Ang 32K prefill ay maaaring tumama sa RAM guard sa 32GB; 16K ay stable. Bawasan ang --ram-reserve-mib o gamitin ang --mmap-experts.
- Walang AVX-512 sa Xeon E5 v3: ang CPU expert pool ay tumatakbo sa AVX2 at mas mabagal kaysa sa 2x3060 reference.
- Walang MTP drafter sa base pack; ang ready-made MTP pack ay nasa Hugging Face, at ang conversion recipe ay nasa docs.

## Mga link

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64-r2)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*Ang Ingles ang opisyal na bersyon ng pahinang ito.*
