# Basalt 3060 12GB

> Tek NVIDIA RTX 3060 12GB (Ampere, sm_86) ve 32GB RAM için MIT çatalı. MTP (spec 2) ile Windows'ta 83.6 tok/s (struct) / 56.1 tok/s (conv) değerine ulaşır; SSD'den okuma %0.

**Ölçülen sonuçlar** — basalt-bench motor zamanlamaları, --spec 0 / --spec 2 (MTP), kv int8, test başına n=1.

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

## Nedir

- sm_86 portu giocom/basalt-3060X2 (sm86-rtx3060 dalı, 6b354c3 commit'i) kaynaklıdır ve orada 2x RTX 3060 + 125GB RAM ile doğrulanmıştır.
- Bu çatal Windows MSVC derleme betiği, tek kart yapılandırmaları, Qwen4 GGUF dönüştürücüsü ve ölçülen değerleri ekler.
- Motor 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, MIT lisansı. Model ağırlıkları paket içinde değildir.

## Gereksinimler

- Windows 10/11 x64 ve CUDA 13 destekli NVIDIA sürücüsü (test: 616.92).
- CUDA 13 çalışma zamanı DLL'leri cublas64_13.dll ve cublasLt64_13.dll, ayrıca VC++ 2015-2022 x64 çalışma zamanı.
- Bu çatalla Qwen4-35B-A3B Q4 için test edilen en düşük RAM 32GB'dır.

## Bilinen sınırlar

- 32GB'da 32K prefill motorun RAM korumasına takılabilir; 16K kararlı. --ram-reserve-mib değerini düşürün veya --mmap-experts kullanın.
- Xeon E5 v3'te AVX-512 yok: CPU uzman havuzu AVX2 ile çalışır ve 2x3060 referansından yavaştır.
- Temel pakette MTP drafter yok; hazır MTP paketi Hugging Face'te, dönüştürme tarifi docs'ta.

## Bağlantılar

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64-r2)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*Bu sayfanın kanonik sürümü İngilizcedir.*
