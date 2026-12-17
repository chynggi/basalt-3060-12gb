# Basalt 3060 12GB

> Fork ya MIT tayari kutumika ya injini ya Basalt kwa NVIDIA RTX 3060 12GB moja (Ampere, sm_86) na 32GB RAM. Ukiwa na MTP (spec 2) hufikia 83.6 tok/s (struct) / 56.1 tok/s (conv) kwenye Windows; 0% husomwa kutoka SSD.

**Matokeo yaliyopimwa** — Muda wa injini kutoka basalt-bench, --spec 0 / --spec 2 (MTP), kv int8, n=1 kwa kila jaribio.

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

## Hii ni nini

- Porti ya sm_86 inatoka giocom/basalt-3060X2 (tawi sm86-rtx3060, commit 6b354c3), ilipojaribiwa kwenye 2x RTX 3060 + 125GB RAM.
- Fork hii inaongeza script ya kujenga MSVC kwa Windows, config za kadi moja, kibadilishi cha Qwen4 GGUF, na namba zilizopimwa.
- Injini 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, leseni ya MIT. Uzito wa modeli haujumuishwi.

## Mahitaji

- Windows 10/11 x64 na dereva wa NVIDIA unaotumia CUDA 13 (ulijaribiwa: 616.92).
- DLL za runtime za CUDA 13: cublas64_13.dll na cublasLt64_13.dll, pamoja na runtime ya VC++ 2015-2022 x64.
- 32GB RAM ndiyo kiwango cha chini kilichojaribiwa kwa Qwen4-35B-A3B Q4 na fork hii.

## Mipaka inayojulikana

- Prefill ya 32K inaweza kugonga ulinzi wa RAM kwenye 32GB; 16K ni thabiti. Punguza --ram-reserve-mib au tumia --mmap-experts.
- Xeon E5 v3 haina AVX-512: bwawa la wataalam wa CPU linatumia AVX2 na ni polepole kuliko rejea ya 2x3060.
- Pakiti ya msingi haijumuishi drafter ya MTP; pakiti ya MTP iko Hugging Face, na mapishi ya ubadilishaji yako docs.

## Viungo

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64-r2)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*Toleo la Kiingereza ndilo toleo rasmi la ukurasa huu.*
