# Basalt 3060 12GB

> ఒక NVIDIA RTX 3060 12GB (Ampere, sm_86) మరియు 32GB RAM కోసం సిద్ధంగా ఉన్న MIT ఫోర్క్. MTP (spec 2)తో Windowsపై 83.6 tok/s (struct) / 56.1 tok/s (conv) వరకు; SSD నుండి 0% చదవబడుతుంది.

**కొలిచిన ఫలితాలు** — basalt-bench ఇంజిన్ టైమింగ్‌లు, --spec 0 / --spec 2 (MTP), kv int8, ప్రతి పరీక్షకు n=1.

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

## ఇది ఏమిటి

- sm_86 పోర్ట్ giocom/basalt-3060X2 (బ్రాంచ్ sm86-rtx3060, కమిట్ 6b354c3) నుండి వచ్చింది; అక్కడ 2x RTX 3060 + 125GB RAMపై పరీక్షించారు.
- ఈ ఫోర్క్ Windows కోసం MSVC బిల్డ్ స్క్రిప్ట్, సింగిల్-కార్డ్ కాన్ఫిగ్‌లు, Qwen4 GGUF కన్వర్టర్ మరియు కొలిచి��� సంఖ్యలను జోడిస్తుంది.
- ఇంజిన్ 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, MIT లైసెన్స్. మోడల్ వెయిట్లు ఇందులో లేవు.

## అవసరాలు

- Windows 10/11 x64 మరియు CUDA 13కు మద్దతిచ్చే NVIDIA డ్రైవర్ (పరీక్షించినది: 616.92).
- CUDA 13 రన్‌టైమ్ DLLలు cublas64_13.dll మరియు cublasLt64_13.dll, దానితో VC++ 2015-2022 x64 రన్‌టైమ్.
- ఈ ఫోర్క్‌తో Qwen4-35B-A3B Q4 కోసం 32GB RAM పరీక్షించిన కనీస మొత్తం.

## తెలిసిన పరిమితులు

- 32GBపై 32K ప్రీఫిల్ ఇంజిన్ RAM గార్డ్‌ను తాకవచ్చు; 16K స్థిరంగా ఉంది. --ram-reserve-mib తగ్గించండి లేదా --mmap-experts వాడండి.
- Xeon E5 v3లో AVX-512 లేదు: CPU ఎక్స్‌పర్ట్ పూల్ AVX2పై నడుస్తుంది, 2x3060 సూచన కంటే నెమ్మది.
- బేస్ ప్యాక్‌లో MTP డ్రాఫ్టర్ లేదు; సిద్ధమైన MTP ప్యాక్ Hugging Faceలో ఉంది, కన్వర్షన్ రెసిపీ docsలో ఉంది.

## లింకులు

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64-r2)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*ఈ పేజీ అధికారిక వెర్షన్ ఆంగ్లంలో ఉంది.*
