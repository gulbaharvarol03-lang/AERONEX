# Gerçek veri QA fixture'ları

Bu klasördeki CSV'ler sentetik veya elle uydurulmuş kayıt içermez.

- `real_sdr_qa002.csv`: Gerçek FAA SDR 2023–2026 dosyalarından, belirtilen parça/bileşen kimliklerini içeren ilk satırların beş alanlık kesitidir. `source_file` ve `source_row` alanları kaynak izlenebilirliğini sağlar. Kaynak SHA-256 değerleri: SDR-2023 `c69fb743a24512fa08d568fb9e88a998a8a13387735fd4f761ed32d1067404ef`, SDR-2024 `9004ac7663c395679b5e7e7b08cbdffd78d7a23b8fb257eedf6f53340ffac6ba`, SDR-2025 `b66cd12ec29fe0420fd5fb76435d865ef2195637c41ba9837021d3f30278e4a4`, SDR-2026 `0e41be240dfd7b09812ad80f3a0b85f97035c86ec341559d04394edfeee25020`.
- `real_reports_qa002.csv` ve `real_pairs_qa002.csv`: Gerçek işlenmiş FAA SDR satırları ve gerçek AeroRepeat çıktısından seçilen çiftlerin küçük kesitidir. Kaynak `processed_sdr.csv` SHA-256: `9d49567a0d2149064f4de3a1329df2ba954020020b8047793dceda82c9cda945`.
- `real_processed_header_qa005.csv`: Gerçek işlenmiş SDR başlık satırıdır.
- `real_raw_header_qa005.csv`: Gerçek ham SDR başlık satırıdır; gerekli normalize kolonları içermediği için QA-005 olumsuz senaryosudur.

Hiçbir fixture, test amacıyla yeni bir gerçek dünya kaydı uydurmak için değiştirilmemiştir.
