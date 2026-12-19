# AERONEX
**Intelligent Maintenance & Logistics Orchestration** · Burdur Aerothon

> Doğru parça. Doğru uçak. Doğru yer. Doğru zaman.

AERONEX, geçmiş havacılık arıza bildirimlerini, tedarikçi kataloglarını ve uçuş kayıtlarını ilişkilendiren araştırma amaçlı karar destek prototipidir.

## Modüller
| Modül | İşlev | Sınır |
|---|---|---|
| AeroRepeat | Geçmiş rapor benzerliği, parça adayları | Arıza teşhisi veya olasılık tahmini değil |
| AeroStock | Parça/bileşen sıklığı ve katalog eşleşmesi | Stok teyidi veya teknik uygunluk değil |
| AeroSlot | UTC tabanlı gözlenen yerde kalış aralıkları | Onaylı bakım penceresi değil |

## Mimari
```mermaid
flowchart LR
 FAA[FAA SDR] --> R[AeroRepeat]
 R --> S[AeroStock]
 ICC[ICCJET] --> S
 BTS[BTS] --> T[AeroSlot]
 R --> G[Genel değerlendirme]
 S --> G
 T --> G
 G --> K[Kanıt kapısı]
 K --> B[Doğrulanmamış atamalar engellenir]
```

## Kurulum
Python 3.11 kullanın. Bu taslak PR #4 bağımlılıklarını esas alır; yayınlanacak commit henüz belirlenmemiştir.
```sh
python -m venv .venv
```
Windows PowerShell: `.venv\Scripts\Activate.ps1`. Linux/macOS: `source .venv/bin/activate`.
```sh
python -m pip install -r requirements.txt
python -m pip check
python -m streamlit run app.py
```
Tarayıcıda http://localhost:8501 adresini açın.

## Veri kaynakları
FAA SDR: https://external.apic4e.faa.gov/sdrs/retrieve/SDR-2023.csv (2024–2026 için yıl değişir).
BTS: https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_12.zip
FAA sicil: https://registry.faa.gov/database/ReleasableAircraft.zip
ICCJET: ekipteki gerçek katalog CSV; tarih ve SHA-256 ile kayıt altına alınmalıdır.
Ham dosyaları GitHub'a yüklemeyin. Farklı veri sürümlerini karıştırmayın.

## Kanıt ve sonuçlar
İrem'in QA sürümünde 253854 FAA kaydı, 68972 rapor çifti, 21226 temiz parça adayı; BTS üzerinde 556335 gözlenen aralık raporlanmıştır. Ayrı MiniLM pilotunda 395 çift başarıyla skorlanmıştır. Ayrıntılar ve sınırlar: docs/competition_report_draft_tr.md ve docs/minilm_real_pilot_results.md. Güncel PR entegrasyon regresyonu bekleniyor.

## Test
```sh
python -m pytest -q tests/test_aeroslot.py tests/test_optimization_gate.py tests/test_app.py
```
Bu komut yalnızca temel kontrolleri kapsar. Tam test paketi, sentetik kayıt politikası denetimi ve gerçek veri dosyaları hazır olduktan sonra çalıştırılmalıdır. Atlanan testler başarı sayılmaz.

## Güvenlik ve sınırlar
Uzman doğrulaması ve gerçek operasyonel görev, stok, maliyet, kapasite kanıtları eksiktir. Sistem uçuşa elverişlilik kararı vermez. MiniLM ayrı araştırma iş akışıdır; mevcut arayüzde etkin model olarak sunulmaz. Lisans ve yayın koşulları ekip tarafından kesinleştirilmelidir.

## Ekip
Gülbahar — proje koordinasyonu; Kayra — AeroStock; İrem — sistem QA ve entegrasyon doğrulaması.

Durum: araştırma prototipi, yayın öncesi taslak. Main merge ve canlı dağıtım henüz onaylanmamıştır.
