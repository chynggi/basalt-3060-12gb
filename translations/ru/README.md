# Basalt 3060 12GB

> Готовый MIT-форк движка Basalt для одной NVIDIA RTX 3060 12GB (Ampere, sm_86) с 32 ГБ ОЗУ. С MTP-драфтером выдаёт до 83.6 ток/с (struct) / 56.1 ток/с (chat) под Windows (spec 2) и 64 / 93 / 63 ток/с (conv / struct / prose) под Linux (spec 3, CUDA 13.5) с пиком 117 ток/с struct (spec 8); 0% экспертов читается с SSD.

**Измеренные результаты** — Тайминги движка из basalt-bench, --spec 0 / --spec 2 (MTP), kv int8, n=1 на тест. Строки Linux: второй хост, та же модель GPU, Xeon E5-2673 v3, 62 ГБ ОЗУ, CUDA 13.5.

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

## Что это

- Порт sm_86 взят из giocom/basalt-3060X2 (ветка sm86-rtx3060, коммит 6b354c3), где он проверен на 2x RTX 3060 и 125 ГБ ОЗУ.
- Этот форк добавляет нативные скрипты сборки MSVC (Windows) и Linux, конфиги на одну карту, конвертер GGUF Qwen4 и измеренные цифры.
- Движок 0.6.2, C++/CUDA, лицензия MIT: MSVC 19.44 + CUDA 13.0.48 на Windows, gcc 16 + CUDA 13.5 на Linux. Веса модели не входят.

## Требования

- Windows 10/11 x64 или Linux x64 и драйвер NVIDIA с поддержкой CUDA 13 (проверено на 616.92 и 620.73).
- Рантайм CUDA 13: DLL cublas64_13.dll и cublasLt64_13.dll плюс VC++ 2015-2022 x64 на Windows; libcudart.so.13, libcublas.so.13 и libcublasLt.so.13 на Linux (системный toolkit или pip-колёса, см. Linux-гайд).
- 32 ГБ ОЗУ — проверенный минимум для Qwen4-35B-A3B Q4 в этом форке.

## Известные ограничения

- Префилл 32K может упереться в RAM-guard на 32 ГБ; 16K работает стабильно. Снизьте --ram-reserve-mib или включите --mmap-experts.
- На Xeon E5 v3 нет AVX-512: пул экспертов на CPU считает на AVX2 и медленнее эталона на 2x3060.
- Базовый пакет не включает MTP-драфтер; готовый MTP-пак есть на Hugging Face, а рецепт конвертации — в docs.

## Ссылки

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64-r2)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*Каноническая версия страницы — английская.*
