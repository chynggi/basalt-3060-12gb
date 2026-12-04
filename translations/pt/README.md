# Basalt 3060 12GB

> Um fork pronto para usar, com licença MIT, do motor Basalt para uma NVIDIA RTX 3060 12GB (Ampere, sm_86) com 32GB de RAM. Roda Qwen4-35B-A3B Q4_K_M a 44-52 tok/s no Windows: 39% dos especialistas na VRAM e 0% lidos do SSD.

**Resultados medidos** — Tempos do motor com basalt-bench, --spec 0, kv int8, n=1 por teste.

| test | tok/s | note |
| --- | ---: | --- |
| conv | 43.9 | 1,048 tokens |
| struct | 51.9 | 7,230 tokens |
| prose | 51.5 | 1,200 tokens |
| prefill 4096 | 1,177 / 1,093 | engine / wall |
| prefill 16384 | 2,165 / 1,920 | engine / wall |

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
- MTP (decodificação especulativa) ainda não está no pacote padrão; os tensores e a receita estão em docs.

## Links

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*A versão canônica desta página é a em inglês.*
