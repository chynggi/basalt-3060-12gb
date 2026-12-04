# Basalt 3060 12GB

> একটি NVIDIA RTX 3060 12GB (Ampere, sm_86) ও 32GB RAM-এর জন্য প্রস্তুত MIT ফর্ক। Windows-এ Qwen4-35B-A3B Q4_K_M চালায় 44-52 tok/s-এ: 39% এক্সপার্ট VRAM-এ, 0% SSD থেকে পড়া হয়।

**মাপা ফলাফল** — basalt-bench ইঞ্জিন টাইমিং, --spec 0, kv int8, প্রতি টেস্টে n=1।

| test | tok/s | note |
| --- | ---: | --- |
| conv | 43.9 | 1,048 tokens |
| struct | 51.9 | 7,230 tokens |
| prose | 51.5 | 1,200 tokens |
| prefill 4096 | 1,177 / 1,093 | engine / wall |
| prefill 16384 | 2,165 / 1,920 | engine / wall |

## এটি কী

- sm_86 পোর্টটি giocom/basalt-3060X2 (ব্রাঞ্চ sm86-rtx3060, কমিট 6b354c3) থেকে, যা 2x RTX 3060 + 125GB RAM-এ যাচাই করা হয়েছে।
- এই ফর্ক Windows MSVC বিল্ড স্ক্রিপ্ট, এক-কার্ড কনফিগ, Qwen4 GGUF কনভার্টার ও মাপা সংখ্যা যোগ করে।
- ইঞ্জিন 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, MIT লাইসেন্স। মডেল ওয়েট অন্তর্ভুক্ত নয়।

## প্রয়োজনীয়তা

- Windows 10/11 x64 এবং CUDA 13 সমর্থিত NVIDIA ড্রাইভার (পরীক্ষিত: 616.92)।
- CUDA 13 রানটাইম DLL: cublas64_13.dll ও cublasLt64_13.dll, সঙ্গে VC++ 2015-2022 x64 রানটাইম।
- এই ফর্কে Qwen4-35B-A3B Q4-এর জন্য 32GB RAM পরীক্ষিত ন্যূনতম।

## জানা সীমাবদ্ধতা

- 32GB-এ 32K প্রিফিল ইঞ্জিনের RAM গার্ডে আটকাতে পারে; 16K স্থিতিশীল। --ram-reserve-mib কমান বা --mmap-experts ব্যবহার করুন।
- Xeon E5 v3-এ AVX-512 নেই: CPU এক্সপার্ট পুল AVX2-তে চলে এবং 2x3060 রেফারেন্সের চেয়ে ধীর।
- MTP (স্পেকুলেটিভ ডিকোডিং) এখনও ডিফল্ট প্যাকে নেই; ড্রাফটার টেনসর ও রেসিপি docs-এ আছে।

## লিংক

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*এই পৃষ্ঠার প্রামাণ্য সংস্করণ ইংরেজি।*
