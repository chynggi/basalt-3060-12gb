# Basalt 3060 12GB

> Fork na MIT da ke shirye don amfani da injin Basalt don NVIDIA RTX 3060 12GB ɗaya (Ampere, sm_86) da 32GB RAM. Da MTP (spec 2) yana kaiwa 83.6 tok/s (struct) / 56.1 tok/s (conv) a Windows; 0% ana karantawa daga SSD.

**Sakamakon da aka auna** — Lokacin injin daga basalt-bench, --spec 0 / --spec 2 (MTP), kv int8, n=1 ga kowane gwaji.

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

## Menene wannan

- Port ɗin sm_86 ya fito daga giocom/basalt-3060X2 (reshe sm86-rtx3060, commit 6b354c3), inda aka gwada shi a kan 2x RTX 3060 + 125GB RAM.
- Wannan fork yana ƙara rubutun ginin MSVC na Windows, saitin kati ɗaya, mai canza Qwen4 GGUF, da lambobin da aka auna.
- Injin 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, lasisin MIT. Ba a haɗa nauyin model ɗin ba.

## Abin da ake buƙata

- Windows 10/11 x64 da direban NVIDIA da ke goyon bayan CUDA 13 (wanda aka gwada: 616.92).
- DLL ɗin runtime na CUDA 13: cublas64_13.dll da cublasLt64_13.dll, tare da runtime na VC++ 2015-2022 x64.
- 32GB RAM shi ne mafi ƙaranci da aka gwada don Qwen4-35B-A3B Q4 da wannan fork.

## Iyakokin da aka sani

- Prefill na 32K na iya cin karo da kariyar RAM a kan 32GB; 16K ɗin ya tabbata. Rage --ram-reserve-mib ko yi amfani da --mmap-experts.
- Xeon E5 v3 ba shi da AVX-512: tafkin ƙwararrun CPU yana aiki da AVX2 kuma ya fi jinkiri fiye da kwatancen 2x3060.
- Babban fakitin ba ya haɗa da MTP drafter; fakitin MTP a shirye yana kan Hugging Face, kuma tsarin canza yana cikin docs.

## Hanyoyi

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64-r2)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*Turanci ne ainihin sigar wannan shafi.*
