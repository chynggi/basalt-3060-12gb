# Basalt 3060 12GB

> Fork MIT pronto para usar do motor Basalt para uma NVIDIA RTX 3060 12GB (Ampere, sm_86) com 32GB de RAM. Com MTP (spec 2) chega a 83.6 tok/s (struct) / 56.1 tok/s (conv) no Windows; 0% lido do SSD.

**Resultados medidos** — Tempos do motor com basalt-bench, --spec 0 / --spec 2 (MTP), kv int8, n=1 por teste.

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

## O que é

- O port para sm_86 vem de giocom/basalt-3060X2 (branch sm86-rtx3060, commit 6b354c3), validado lá em 2x RTX 3060 + 125GB de RAM.
- Este fork adiciona script de build MSVC nativo para Windows, configs de uma placa, conversor GGUF do Qwen4 e números medidos.
- Motor 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, licença MIT. Não inclui pesos do modelo.

## Requisitos

- Windows 10/11 x64 com driver NVIDIA compatível com CUDA 13 (testado: 616.92).
- DLLs de runtime CUDA 13: cublas64_13.dll e cublasLt64_13.dll, além do runtime VC++ 2015-2022 x64.
- 32GB de RAM é o mínimo testado para Qwen4-35B-A3B Q4 com este fork.

## Limites conhecidos

- Prefill de 32K pode acionar a proteção de RAM com 32GB; 16K é estável. Reduza --ram-reserve-mib ou use --mmap-experts.
- O Xeon E5 v3 não tem AVX-512: o pool de especialistas na CPU usa AVX2 e é mais lento que a referência 2x3060.
- O pacote base não inclui o drafter MTP; o pacote MTP pronto está no Hugging Face e a receita de conversão está em docs.

## Links

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64-r2)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*A versão canônica desta página é a em inglês.*
