# Basalt 3060 12GB

> نسخة جاهزة برخصة MIT من محرك Basalt لبطاقة NVIDIA RTX 3060 12GB واحدة (Ampere، sm_86) مع 32GB ذاكرة. تشغّل Qwen4-35B-A3B Q4_K_M بسرعة 44-52 tok/s على Windows: 39% من الخبراء في VRAM و0% تُقرأ من SSD.

**نتائج مقيسة** — توقيتات المحرك من basalt-bench، ‏--spec 0، ‏kv int8، ‏n=1 لكل اختبار.

| test | tok/s | note |
| --- | ---: | --- |
| conv | 43.9 | 1,048 tokens |
| struct | 51.9 | 7,230 tokens |
| prose | 51.5 | 1,200 tokens |
| prefill 4096 | 1,177 / 1,093 | engine / wall |
| prefill 16384 | 2,165 / 1,920 | engine / wall |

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
- MTP (فك تشفير تخميني) ليس في الحزمة الافتراضية بعد؛ التنسورات وطريقة التحويل في docs.

## روابط

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*النسخة الإنجليزية هي النسخة المرجعية لهذه الصفحة.*
