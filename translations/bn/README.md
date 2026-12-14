# Basalt 3060 12GB

> একটি NVIDIA RTX 3060 12GB (Ampere, sm_86) ও 32GB RAM-এর জন্য MIT ফর্ক। MTP (spec 2) সহ Windows-এ 83.6 tok/s (struct) / 56.1 tok/s (conv) পর্যন্ত; 0% SSD থেকে পড়া হয়।

**মাপা ফলাফল** — basalt-bench ইঞ্জিন টাইমিং, --spec 0 / --spec 2 (MTP), kv int8, প্রতি টেস্টে n=1।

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
- বেস প্যাকে MTP ড্রাফটার নেই; রেডিমেড MTP প্যাক Hugging Face-এ আছে এবং কনভার্সন রেসিপি docs-এ আছে।

## লিংক

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64-r2)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*এই পৃষ্ঠার প্রামাণ্য সংস্করণ ইংরেজি।*
