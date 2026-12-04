# Basalt 3060 12GB

> Un fork listo para usar, con licencia MIT, del motor Basalt para una NVIDIA RTX 3060 12GB (Ampere, sm_86) con 32GB de RAM. Ejecuta Qwen4-35B-A3B Q4_K_M a 44-52 tok/s en Windows: 39% de los expertos en VRAM y 0% leídos del SSD.

**Resultados medidos** — Tiempos del motor con basalt-bench, --spec 0, kv int8, n=1 por prueba.

| test | tok/s | note |
| --- | ---: | --- |
| conv | 43.9 | 1,048 tokens |
| struct | 51.9 | 7,230 tokens |
| prose | 51.5 | 1,200 tokens |
| prefill 4096 | 1,177 / 1,093 | engine / wall |
| prefill 16384 | 2,165 / 1,920 | engine / wall |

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
- MTP (decodificación especulativa) aún no está en el paquete por defecto; los tensores y la receta están en docs.

## Enlaces

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*La versión canónica de esta página es la inglesa.*
