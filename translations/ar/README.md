# Basalt 3060 12GB

> نسخة MIT من محرك Basalt لبطاقة NVIDIA RTX 3060 12GB (Ampere، sm_86) مع 32GB ذاكرة. مع MTP (spec 2) تصل إلى 83.6 tok/s (struct) / 56.1 tok/s (conv) على Windows؛ 0% قراءة من SSD.

**نتائج مقيسة** — توقيتات المحرك من basalt-bench، ‏--spec 0 / --spec 2 (MTP)، ‏kv int8، ‏n=1 لكل اختبار.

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

## ما هذا

- منفذ sm_86 مأخوذ من giocom/basalt-3060X2 (فرع sm86-rtx3060، التزام 6b354c3)، وقد جُرّب هناك على بطاقتين و125GB ذاكرة.
- تضيف هذه النسخة سكربت بناء MSVC أصليًا لويندوز، وإعدادات لبطاقة واحدة، ومحوّل GGUF لـ Qwen4، وأرقامًا مقيسة.
- المحرك 0.6.2، CUDA 13.0.48، MSVC 19.44، C++/CUDA، رخصة MIT. لا تُضمَّن أوزان النموذج.

## المتطلبات

- Windows 10/11 x64 وتعريف NVIDIA يدعم CUDA 13 (المُختبَر: 616.92).
- مكتبتا CUDA 13: cublas64_13.dll وcublasLt64_13.dll، مع runtime ‏VC++ 2015-2022 x64.
- ذاكرة 32GB هي الحد الأدنى المُختبَر لـ Qwen4-35B-A3B Q4 مع هذه النسخة.

## حدود معروفة

- قد يُطلق prefill بحجم 32K حماية الذاكرة على 32GB؛ أما 16K فمستقر. خفّض --ram-reserve-mib أو استخدم --mmap-experts.
- لا يوجد AVX-512 في Xeon E5 v3: يعمل مجمّع الخبراء على AVX2 وهو أبطأ من مرجع 2x3060.
- الحزمة الأساسية لا تتضمن مدقق MTP؛ الحزمة الجاهزة على Hugging Face ووصفة التحويل في docs.

## روابط

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64-r2)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*النسخة الإنجليزية هي النسخة المرجعية لهذه الصفحة.*
