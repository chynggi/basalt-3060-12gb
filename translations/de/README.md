# Basalt 3060 12GB

> MIT-Fork der Basalt-Engine für eine NVIDIA RTX 3060 12GB (Ampere, sm_86) mit 32GB RAM. Mit MTP (spec 2) erreicht er bis zu 83.6 tok/s (struct) / 56.1 tok/s (conv) unter Windows; 0% vom SSD gelesen.

**Gemessene Ergebnisse** — Engine-Zeiten aus basalt-bench, --spec 0 / --spec 2 (MTP), kv int8, n=1 je Test.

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

## Was das ist

- Der sm_86-Port stammt aus giocom/basalt-3060X2 (Branch sm86-rtx3060, Commit 6b354c3) und wurde dort auf 2x RTX 3060 + 125GB RAM geprüft.
- Dieser Fork ergänzt ein natives Windows-MSVC-Buildskript, Ein-Karten-Configs, einen Qwen4-GGUF-Konverter und Messwerte.
- Engine 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, MIT-Lizenz. Es werden keine Modellgewichte ausgeliefert.

## Voraussetzungen

- Windows 10/11 x64 mit einem NVIDIA-Treiber für CUDA 13 (getestet: 616.92).
- CUDA-13-Runtime-DLLs cublas64_13.dll und cublasLt64_13.dll sowie die VC++-2015-2022-x64-Runtime.
- 32GB RAM sind das getestete Minimum für Qwen4-35B-A3B Q4 mit diesem Fork.

## Bekannte Grenzen

- 32K-Prefill kann bei 32GB den RAM-Guard auslösen; 16K ist stabil. --ram-reserve-mib senken oder --mmap-experts nutzen.
- Kein AVX-512 auf Xeon E5 v3: Der CPU-Expertenpool läuft mit AVX2 und ist langsamer als die 2x3060-Referenz.
- Das Basispaket enthält keinen MTP-Drafter; das fertige MTP-Paket gibt es auf Hugging Face, das Konvertierungsrezept steht in docs.

## Links

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64-r2)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*Die kanonische Fassung dieser Seite ist Englisch.*
