# Basalt 3060 12GB

> ஒரு NVIDIA RTX 3060 12GB (Ampere, sm_86) மற்றும் 32GB RAM-க்கான தயார் MIT ஃபோர்க். MTP (spec 2) உடன் Windows-இல் 83.6 tok/s (struct) / 56.1 tok/s (conv) வரை; SSD-இல் இருந்து 0% படிக்கப்படுகிறது.

**அளவிடப்பட்ட முடிவுகள்** — basalt-bench இன்ஜின் நேரங்கள், --spec 0 / --spec 2 (MTP), kv int8, ஒரு சோதனைக்கு n=1.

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

## இது என்ன

- sm_86 போர்ட் giocom/basalt-3060X2 (கிளை sm86-rtx3060, கமிட் 6b354c3) இல் இருந்து வந்தது; அங்கு 2x RTX 3060 + 125GB RAM-இல் சோதிக்கப்பட்டது.
- இந்த ஃபோர்க் Windows-க்கான MSVC கட்டுமான ஸ்கிரிப்ட், ஒற்றை-கார்டு கட்டமைப்புகள், Qwen4 GGUF மாற்றி மற்றும் அளவிடப்பட்ட எண்களைச் சேர்க்கிறது.
- இன்ஜின் 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, MIT உரிமம். மாடல் எடைகள் இல்லை.

## தேவைகள்

- Windows 10/11 x64 மற்றும் CUDA 13-ஐ ஆதரிக்கும் NVIDIA இயக்கி (சோதித்தது: 616.92).
- CUDA 13 இயக்க நேர DLL-கள் cublas64_13.dll மற்றும் cublasLt64_13.dll, உடன் VC++ 2015-2022 x64 இயக்க நேரம்.
- இந்த ஃபோர்க்குடன் Qwen4-35B-A3B Q4-க்கு 32GB RAM சோதிக்கப்பட்ட குறைந்தபட்சம்.

## அறியப்பட்ட வரம்புகள்

- 32GB-இல் 32K ப்ரீஃபில் இன்ஜின் RAM காவலுடன் மோதலாம்; 16K நிலையானது. --ram-reserve-mib குறைக்கவும் அல்லது --mmap-experts பயன்படுத்தவும்.
- Xeon E5 v3-இல் AVX-512 இல்லை: CPU நிபுணர் குளம் AVX2-இல் இயங்குகிறது, 2x3060 குறிப்பை விட மெதுவானது.
- அடிப்படை பேக்கில் MTP டிராஃப்டர் இல்லை; தயார் MTP பேக் Hugging Face-இல் உள்ளது, மாற்ற செய்முறை docs-இல் உள்ளது.

## இணைப்புகள்

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64-r2)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*இந்தப் பக்கத்தின் அதிகாரப்பூர்வ பதிப்பு ஆங்கிலம்.*
