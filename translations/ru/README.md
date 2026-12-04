# Basalt 3060 12GB

> Готовый MIT-форк движка Basalt для одной NVIDIA RTX 3060 12GB (Ampere, sm_86) с 32 ГБ ОЗУ. Запускает Qwen4-35B-A3B Q4_K_M на 44-52 ток/с под Windows: 39% экспертов в VRAM, 0% читается с SSD.

**Измеренные результаты** — Тайминги движка из basalt-bench, --spec 0, kv int8, n=1 на тест.

| test | tok/s | note |
| --- | ---: | --- |
| conv | 43.9 | 1,048 tokens |
| struct | 51.9 | 7,230 tokens |
| prose | 51.5 | 1,200 tokens |
| prefill 4096 | 1,177 / 1,093 | engine / wall |
| prefill 16384 | 2,165 / 1,920 | engine / wall |

## Что это

- Порт sm_86 взят из giocom/basalt-3060X2 (ветка sm86-rtx3060, коммит 6b354c3), где он проверен на 2x RTX 3060 и 125 ГБ ОЗУ.
- Этот форк добавляет нативную сборку MSVC для Windows, конфиги на одну карту, конвертер GGUF Qwen4 и измеренные цифры.
- Движок 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, лицензия MIT. Веса модели не входят.

## Требования

- Windows 10/11 x64 и драйвер NVIDIA с поддержкой CUDA 13 (проверено на 616.92).
- DLL рантайма CUDA 13: cublas64_13.dll и cublasLt64_13.dll, плюс рантайм VC++ 2015-2022 x64.
- 32 ГБ ОЗУ — проверенный минимум для Qwen4-35B-A3B Q4 в этом форке.

## Известные ограничения

- Префилл 32K может упереться в RAM-guard на 32 ГБ; 16K работает стабильно. Снизьте --ram-reserve-mib или включите --mmap-experts.
- На Xeon E5 v3 нет AVX-512: пул экспертов на CPU считает на AVX2 и медленнее эталона на 2x3060.
- MTP (спекулятивное декодирование) пока не входит в базовый пак; тензоры драфтера и рецепт есть в docs.

## Ссылки

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*Каноническая версия страницы — английская.*
