# Basalt 3060 12GB

> ایک NVIDIA RTX 3060 12GB (Ampere، sm_86) اور 32GB RAM کے لیے تیار MIT فورک۔ Windows پر Qwen4-35B-A3B Q4_K_M کو 44-52 tok/s پر چلاتا ہے: 39% ماہر VRAM میں، 0% SSD سے پڑھے جاتے ہیں۔

**ماپے گئے نتائج** — basalt-bench انجن ٹائمنگ، --spec 0، kv int8، فی ٹیسٹ n=1۔

| test | tok/s | note |
| --- | ---: | --- |
| conv | 43.9 | 1,048 tokens |
| struct | 51.9 | 7,230 tokens |
| prose | 51.5 | 1,200 tokens |
| prefill 4096 | 1,177 / 1,093 | engine / wall |
| prefill 16384 | 2,165 / 1,920 | engine / wall |

## یہ کیا ہے

- sm_86 پورٹ giocom/basalt-3060X2 (برانچ sm86-rtx3060، کمٹ 6b354c3) سے ہے، جہاں اسے 2x RTX 3060 + 125GB RAM پر جانچا گیا۔
- یہ فورک Windows MSVC بلڈ اسکرپٹ، سنگل کارڈ کنفگ، Qwen4 GGUF کنورٹر اور ماپے گئے اعداد شامل کرتا ہے۔
- انجن 0.6.2، CUDA 13.0.48، MSVC 19.44، C++/CUDA، MIT لائسنس۔ ماڈل ویٹ شامل نہیں۔

## تقاضے

- Windows 10/11 x64 اور CUDA 13 کی حمایت کرنے والا NVIDIA ڈرائیور (جانچا گیا: 616.92)۔
- CUDA 13 رن ٹائم DLL: cublas64_13.dll اور cublasLt64_13.dll، نیز VC++ 2015-2022 x64 رن ٹائم۔
- اس فورک کے ساتھ Qwen4-35B-A3B Q4 کے لیے 32GB RAM جانچا گیا کم از کم ہے۔

## معلوم حدود

- 32GB پر 32K پریفِل انجن کے RAM گارڈ سے ٹکرا سکتا ہے؛ 16K مستحکم ہے۔ --ram-reserve-mib کم کریں یا --mmap-experts دیں۔
- Xeon E5 v3 میں AVX-512 نہیں: CPU ماہر پول AVX2 پر چلتا ہے اور 2x3060 حوالے سے سست ہے۔
- MTP (تخمینی ڈیکوڈنگ) ابھی ڈیفالٹ پیک میں نہیں؛ ڈرافٹر ٹینسر اور ترکیب docs میں ہیں۔

## روابط

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*اس صفحے کا مستند نسخہ انگریزی ہے۔*
