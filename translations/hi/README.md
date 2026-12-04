# Basalt 3060 12GB

> एक NVIDIA RTX 3060 12GB (Ampere, sm_86) और 32GB RAM के लिए तैयार MIT फोर्क। Windows पर Qwen4-35B-A3B Q4_K_M को 44-52 tok/s पर चलाता है: 39% एक्सपर्ट VRAM में, 0% SSD से पढ़े जाते हैं।

**मापे गए परिणाम** — basalt-bench इंजन टाइमिंग, --spec 0, kv int8, प्रति टेस्ट n=1।

| test | tok/s | note |
| --- | ---: | --- |
| conv | 43.9 | 1,048 tokens |
| struct | 51.9 | 7,230 tokens |
| prose | 51.5 | 1,200 tokens |
| prefill 4096 | 1,177 / 1,093 | engine / wall |
| prefill 16384 | 2,165 / 1,920 | engine / wall |

## यह क्या है

- sm_86 पोर्ट giocom/basalt-3060X2 (ब्रांच sm86-rtx3060, कमिट 6b354c3) से है, जहाँ इसे 2x RTX 3060 + 125GB RAM पर जाँचा गया।
- यह फोर्क Windows MSVC बिल्ड स्क्रिप्ट, सिंगल-कार्ड कॉन्फ़िग, Qwen4 GGUF कन्वर्टर और मापे गए आंकड़े जोड़ता है।
- इंजन 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, MIT लाइसेंस। मॉडल वेट शामिल नहीं हैं।

## आवश्यकताएँ

- Windows 10/11 x64 और CUDA 13 समर्थन वाला NVIDIA ड्राइवर (परीक्षित: 616.92)।
- CUDA 13 रनटाइम DLL cublas64_13.dll और cublasLt64_13.dll, साथ में VC++ 2015-2022 x64 रनटाइम।
- इस फोर्क के साथ Qwen4-35B-A3B Q4 के लिए 32GB RAM परीक्षित न्यूनतम है।

## ज्ञात सीमाएँ

- 32GB पर 32K प्रीफिल इंजन के RAM गार्ड से टकरा सकता है; 16K स्थिर है। --ram-reserve-mib घटाएँ या --mmap-experts दें।
- Xeon E5 v3 में AVX-512 नहीं है: CPU एक्सपर्ट पूल AVX2 पर चलता है और 2x3060 संदर्भ से धीमा है।
- MTP (स्पेकुलेटिव डिकोडिंग) अभी डिफ़ॉल्ट पैक में नहीं है; ड्राफ्टर टेंसर और रेसिपी docs में हैं।

## लिंक

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*इस पृष्ठ का आधिकारिक संस्करण अंग्रेज़ी है।*
