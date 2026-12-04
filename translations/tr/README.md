# Basalt 3060 12GB

> Tek NVIDIA RTX 3060 12GB (Ampere, sm_86) ve 32GB RAM için kullanıma hazır MIT çatalı. Windows'ta Qwen4-35B-A3B Q4_K_M'yi 44-52 tok/s ile çalıştırır: uzmanların %39'u VRAM'de, %0'ı SSD'den okunur.

**Ölçülen sonuçlar** — basalt-bench motor zamanlamaları, --spec 0, kv int8, test başına n=1.

| test | tok/s | note |
| --- | ---: | --- |
| conv | 43.9 | 1,048 tokens |
| struct | 51.9 | 7,230 tokens |
| prose | 51.5 | 1,200 tokens |
| prefill 4096 | 1,177 / 1,093 | engine / wall |
| prefill 16384 | 2,165 / 1,920 | engine / wall |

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
- MTP (spekülatif kod çözme) henüz varsayılan pakette değil; drafter tensörleri ve tarif docs içinde.

## Bağlantılar

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*Bu sayfanın kanonik sürümü İngilizcedir.*
