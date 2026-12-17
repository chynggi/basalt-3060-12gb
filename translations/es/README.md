# Basalt 3060 12GB

> Un fork MIT listo para usar del motor Basalt para una NVIDIA RTX 3060 12GB (Ampere, sm_86) con 32GB de RAM. Con MTP (spec 2) alcanza hasta 83.6 tok/s (struct) / 56.1 tok/s (conv) en Windows; 0% leído del SSD.

**Resultados medidos** — Tiempos del motor con basalt-bench, --spec 0 / --spec 2 (MTP), kv int8, n=1 por prueba.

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

## Qué es

- El port a sm_86 viene de giocom/basalt-3060X2 (rama sm86-rtx3060, commit 6b354c3), validado allí en 2x RTX 3060 + 125GB de RAM.
- Este fork añade un script de compilación MSVC nativo para Windows, configuraciones de una tarjeta, un conversor GGUF de Qwen4 y cifras medidas.
- Motor 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, licencia MIT. No incluye pesos del modelo.

## Requisitos

- Windows 10/11 x64 con un driver NVIDIA compatible con CUDA 13 (probado: 616.92).
- DLL de runtime CUDA 13: cublas64_13.dll y cublasLt64_13.dll, más el runtime VC++ 2015-2022 x64.
- 32GB de RAM es el mínimo probado para Qwen4-35B-A3B Q4 con este fork.

## Límites conocidos

- El prefill de 32K puede activar el guard de RAM con 32GB; 16K es estable. Baja --ram-reserve-mib o usa --mmap-experts.
- El Xeon E5 v3 no tiene AVX-512: el pool de expertos en CPU usa AVX2 y es más lento que la referencia 2x3060.
- El paquete base no incluye el drafter MTP; el paquete MTP listo está en Hugging Face y la receta de conversión está en docs.

## Enlaces

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64-r2)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*La versión canónica de esta página es la inglesa.*
