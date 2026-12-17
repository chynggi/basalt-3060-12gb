# Basalt 3060 12GB

> एका NVIDIA RTX 3060 12GB (Ampere, sm_86) आणि 32GB RAM साठी तयार MIT फोर्क. MTP (spec 2) सह Windows वर 83.6 tok/s (struct) / 56.1 tok/s (conv) पर्यंत; SSD वरून 0% वाचले जाते.

**मोजलेले निकाल** — basalt-bench इंजिन टाइमिंग, --spec 0 / --spec 2 (MTP), kv int8, प्रति चाचणी n=1.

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

## हे काय आहे

- sm_86 पोर्ट giocom/basalt-3060X2 (शाखा sm86-rtx3060, कमिट 6b354c3) मधून आला आहे; तिथे तो 2x RTX 3060 + 125GB RAM वर तपासला गेला.
- हा फोर्क Windows साठी MSVC बिल्ड स्क्रिप्ट, सिंगल-कार्ड कॉन्फिग, Qwen4 GGUF कन्व्हर्टर आणि मोजलेले आकडे जोडतो.
- इंजिन 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, MIT परवाना. मॉडेल वेट्स समाविष्ट नाहीत.

## आवश्यकता

- Windows 10/11 x64 आणि CUDA 13 ला समर्थन देणारा NVIDIA ड्रायव्हर (चाचणी: 616.92).
- CUDA 13 रनटाइम DLL cublas64_13.dll आणि cublasLt64_13.dll, तसेच VC++ 2015-2022 x64 रनटाइम.
- या फोर्कसह Qwen4-35B-A3B Q4 साठी 32GB RAM ही तपासलेली किमान आवश्यकता आहे.

## ज्ञात मर्यादा

- 32GB वर 32K प्रीफिल इंजिनच्या RAM गार्डला भिडू शकते; 16K स्थिर आहे. --ram-reserve-mib कमी करा किंवा --mmap-experts वापरा.
- Xeon E5 v3 मध्ये AVX-512 नाही: CPU एक्सपर्ट पूल AVX2 वर चालतो आणि 2x3060 संदर्भापेक्षा हळू आहे.
- बेस पॅकमध्ये MTP ड्राफ्टर नाही; तयार MTP पॅक Hugging Face वर आहे आणि कन्व्हर्जन रेसिपी docs मध्ये आहे.

## दुवे

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64-r2)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*या पानाची अधिकृत आवृत्ती इंग्रजी आहे.*
