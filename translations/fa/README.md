# Basalt 3060 12GB

> انشعاب MIT آماده برای موتور Basalt روی یک NVIDIA RTX 3060 12GB (Ampere، sm_86) با 32GB حافظه. با MTP (spec 2) روی Windows تا 83.6 tok/s (struct) / 56.1 tok/s (conv) می‌رسد؛ 0% از SSD خوانده می‌شود.

**نتایج اندازه‌گیری‌شده** — زمان‌های موتور از basalt-bench، ‏--spec 0 / --spec 2 (MTP)، ‏kv int8، ‏n=1 برای هر آزمون.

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

## این چیست

- پورت sm_86 از giocom/basalt-3060X2 (شاخه sm86-rtx3060، کامیت 6b354c3) می‌آید، جایی که روی 2x RTX 3060 + 125GB حافظه آزمایش شده است.
- این انشعاب اسکریپت ساخت MSVC برای Windows، پیکربندی‌های یک‌کارتی، مبدل Qwen4 GGUF و اعداد اندازه‌گیری‌شده را اضافه می‌کند.
- موتور 0.6.2، CUDA 13.0.48، MSVC 19.44، C++/CUDA، پروانه MIT. وزن‌های مدل ارائه نمی‌شود.

## نیازمندی‌ها

- Windows 10/11 x64 و درایور NVIDIA با پشتیبانی CUDA 13 (آزمایش‌شده: 616.92).
- کتابخانه‌های زمان اجرای CUDA 13: cublas64_13.dll و cublasLt64_13.dll، همراه با زمان اجرای VC++ 2015-2022 x64.
- 32GB حافظه کمینهٔ آزمایش‌شده برای Qwen4-35B-A3B Q4 با این انشعاب است.

## محدودیت‌های شناخته‌شده

- پیش‌پرکردن 32K روی 32GB ممکن است به محافظ حافظهٔ موتور برخورد کند؛ 16K پایدار است. --ram-reserve-mib را کم کنید یا از --mmap-experts استفاده کنید.
- Xeon E5 v3 فاقد AVX-512 است: استخر متخصص‌های CPU روی AVX2 اجرا می‌شود و از مرجع 2x3060 کندتر است.
- بستهٔ پایه دربردارندهٔ درفت‌کنندهٔ MTP نیست؛ بستهٔ آمادهٔ MTP روی Hugging Face است و دستور تبدیل در docs آمده است.

## پیوندها

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64-r2)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*نسخهٔ مرجع این صفحه انگلیسی است.*
