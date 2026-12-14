# Basalt 3060 12GB

> ایک NVIDIA RTX 3060 12GB (Ampere، sm_86) اور 32GB RAM کے لیے MIT فورک۔ MTP (spec 2) کے ساتھ Windows پر 83.6 tok/s (struct) / 56.1 tok/s (conv) تک؛ 0% SSD سے پڑھا جاتا ہے۔

**ماپے گئے نتائج** — basalt-bench انجن ٹائمنگ، --spec 0 / --spec 2 (MTP)، kv int8، فی ٹیسٹ n=1۔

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
- بنیادی پیک میں MTP ڈرافٹر شامل نہیں؛ تیار MTP پیک Hugging Face پر ہے اور کنورژن ترکیب docs میں ہے۔

## روابط

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64-r2)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*اس صفحے کا مستند نسخہ انگریزی ہے۔*
