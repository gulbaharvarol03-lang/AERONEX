# AeroStock Final Envanter ve Lojistik Doğrulama Raporu

- **Dal (Branch):** `fix/aeroslot-time-validation`
- **Güncelleme Tarihi:** 19 Aralık 2026
- **Kapsam:** Gerçek ICCJET envanter CSV (`35.212` kayıt), gerçek `full_stock_candidates.csv` (`21.416` kayıt) ve gerçek FAA `SDR-2026.csv` (`57.426` kayıt) bağımsız doğrulaması; `modules/inventory_match.py` ve `modules/stock_logistics.py` modül iyileştirmeleri; katalog eşleşmesi ile operasyonel stok uygunluğunun ayrılması; sentetik verisiz gerçek veri test paketi.
- **Korunan Sınırlar:** `app.py` ve `requirements.txt` dosyalarına dokunulmamış, `main` dalına merge veya deploy yapılmamıştır.

---

## Özet Denetim ve İyileştirme Tablosu

| Konu / Bulgu | Durum | Yapılan İşlem ve Doğrulama Sonucu |
| :--- | :---: | :--- |
| Gerçek ICCJET CSV (`35.212` satır) ve `384` eşleşme | **Doğrulandı** | SHA-256 (`b83bbf97...`) birebir doğrulandı. `384` katalog eşleşmesinin (`70` benzersiz parça) yalnızca **`256` satırı** operasyonel olarak uygun bulunmuş, **`128` servis dışı/sertifikasız kayıt** (`124` `As removed`, `1` `Beyond economical repair`, `1` `In workshop`, `1` `Repairable`, `1` `Surplus`) elenmiştir. |
| Katalog eşleşmesi vs. operasyonel stok uygunluğu | **Giderildi** | `modules/inventory_match.py` içinde `catalog_matched` (`supplier_listed_only`) ile `operational_stock_eligible` (`has_positive_qty & is_serviceable_condition`) ve `optimization_ready=False` sütunları ayrılmıştır. |
| `inventory_match.py` miktar, durum ve tekrarlı kayıt kontrolleri | **Giderildi** | Sayısal `qty > 0`, servis verilebilir `condition` filtresi, büyük/küçük harf normalizasyonu ve `supplier_listing_count` sayacı eklenmiştir. |
| `stock_logistics.py` tarih, geçerlilik ve durum kontrolleri | **Giderildi** | `arrival_utc <= valid_until_utc`, `inventory_as_of_utc <= valid_until_utc`, opsiyonel `event_date` tutarlılığı ve `condition` filtresi eklenmiştir. |
| Stok rezervasyonu ve fiziksel parça kimliği (CAGE/OEM) | **Açık Kısıt** | `stock_logistics.py` durumsuz (stateless) çalışır ve rezervasyon yapmaz; ICCJET tablosunda üretici/CAGE kodu ve FAA Form 8130-3 sertifikası bulunmadığından `optimization_ready=False` tutulmuştur. |
| Sentetik test verilerinin temizlenmesi | **Giderildi** | `tests/test_aerostock_final_validation.py` içindeki tüm sentetik veriler kaldırılmış; yalnızca gerçek dosyalarla çalışan testler bırakılmıştır. |
| Operasyonel lojistik/transfer veri seti testi | **Eksik Test** | Kamuya açık gerçek lojistik/transfer veri seti bulunmadığından sentetik veri üretilmemiş, `test_real_logistics_transfer_dataset` testi `pytest.skip` ile eksik test olarak raporlanmıştır. |

---

## 1. Gerçek ICCJET Envanter CSV Veri Kalitesi ve Bağımsız Doğrulama

### 1.1 Doğrulanan Dosya Kimlikleri (SHA-256)
- **ICCJET Ham Envanter CSV (`data/raw/iccjet-aircraft-parts-stock (1).csv`):**
  - **SHA-256:** `b83bbf97b9bbe2a801b3890237b19ef4c0ba087e9bd7ba0e8caef56fba005916` (ekip kayıtlarıyla birebir aynı)
  - **Boyut:** `35.212` satır, `8` sütun (`part_number`, `description`, `aircraft_or_engine`, `system`, `condition`, `condition_code`, `qty`, `cycles_remaining`)
  - **Benzersiz `part_number`:** `35.212` (her satır farklı parça numarasına sahiptir)
- **Aday Havuzu (`data/raw/full_stock_candidates.csv`):**
  - **SHA-256:** `522045e6c07c5ad7187542c6d5ef357517a6d4d14f58591e2865876bb9788a58`
  - **Boyut:** `21.416` satır, `6` sütun (`report_id`, `prior_report_id`, `similarity`, `field`, `part_identifier`, `status`)

### 1.2 ICCJET Veri Kalitesi ve `Condition` Dağılımı (`35.212` Kayıt)
- **Miktar (`qty`) Kalitesi:** `35.212` kaydın tamamı sayısal ve pozitiftir (`min = 1`, `medyan = 3`, `maks = 669.103`; `<= 0` veya metin `qty` kaydı `0` adettir).
- **Durum (`condition` / `condition_code`) Dağılımı:**
  - `As removed` (`AR`): **24.791** (%70,40 — uçağa doğrudan takılamaz, sertifikasız)
  - `New surplus` (`NS`): **4.996** (%14,19)
  - `Overhauled` (`OH`): **1.113** (%3,16)
  - `Inspected` (`IN`): **1.045** (%2,97)
  - `Surplus` (`SU`): **962** (%2,73)
  - `New` (`NE`): **934** (%2,65)
  - `Repaired` (`RP`): **362** (%1,03)
  - `In workshop` (`WS`): **317** (%0,90 — atölyede, hazır değil)
  - `Serviceable` (`SV`): **291** (%0,83)
  - `Repairable` (`RE`): **144** (%0,41 — tamir gerektirir)
  - `Unserviceable` (`US`): **92** (%0,26 — servis dışı)
  - `Tested` (`TS`): **70** (%0,20)
  - `Beyond economical repair` (`BER`): **66** (%0,19 — ekonomik onarım dışı / hurda adayı)
  - `Modified` (`MD`): **26** (%0,07)
  - `Scrap` (`SC`): **2** (%0,01 — hurda)
  - `Core` (`CO`): **1** (%0,003 — çekirdek iade parçası)

---

## 2. Katalog Eşleşmesi vs. Operasyonel Stok Uygunluğu Karşılaştırması

| Metrik | Önceki Ham Eşleşme | Güncel `match_inventory` Sonucu | Fark ve Operasyonel Anlamı |
| :--- | :---: | :---: | :--- |
| **Katalog Eşleşmesi (`catalog_matched`)** | 384 satır (70 benzersiz parça) | **384 satır** (`70` benzersiz parça) | Parça numarası düzeyindeki önceki 384 eşleşme birebir doğrulanmıştır. |
| **Operasyonel Stok Uygunluğu (`operational_stock_eligible`)** | Ayrım yoktu (tümü aynı görünüyordu) | **256 satır** (`True`) / **128 satır** (`False`) | Servis dışı veya belgesiz **128 eşleşme** (`As removed`: 124, `Beyond economical repair`: 1, `In workshop`: 1, `Repairable`: 1, `Surplus`: 1) operasyonel havuzdan ayrılmıştır. |
| **Optimizasyon Hazırlığı (`optimization_ready`)** | `False` (`0`) | **`False` (`0 / 384`)** | Üretici/CAGE kodu, uçak modeli doğrulaması ve FAA Form 8130-3 sertifikası olmadan otomasyona verilmez. |

### 2.1 Gerçek `data/raw/SDR-2026.csv` Özeti
- **SHA-256:** `0e41be240dfd7b09812ad80f3a0b85f97035c86ec341559d04394edfeee25020`
- **Kayıt / Sütun:** `57.426` kayıt, `76` sütun (`PartNumber`: `23.420` dolu / `10.684` benzersiz; `ComponentPartNumber`: `758` dolu / `473` benzersiz; önceki `57.021` satırlık manifest snapshot'ına göre `+405` yeni 2026 SDR kaydı).

---

## 3. Güncellenen Modüller (`modules/inventory_match.py` ve `modules/stock_logistics.py`)

### 3.1 `modules/inventory_match.py` İyileştirmeleri
- **Katalog vs. Operasyonel Ayrım:** Her eşleşmeye `catalog_matched=True`, `inventory_status="supplier_listed_only"`, `operational_stock_eligible` (`has_positive_qty & is_serviceable_condition`) ve `optimization_ready=False` sütunları eklenmiştir.
- **Veri Temizliği ve Filtreler:** `part_number` ve `part_identifier` alanları `.strip().upper()` ile normalize edilmiş; sayısal `qty > 0` ve servis verilebilir `condition` (`NEW`, `INSPECTED`, `OVERHAULED`, `REPAIRED`, `TESTED`, `SERVICEABLE`) kontrolleri eklenmiştir.
- **Tekrarlı Kayıt Görünürlüğü:** Envanterdeki tekrarlı parça satırlarının bağımsız fiziksel depo kaynağı sanılmaması için `supplier_listing_count` sütunu hesaplanmaktadır.

### 3.2 `modules/stock_logistics.py` İyileştirmeleri
- **Geçerlilik ve Zaman Tutarlılığı:** `arrival_utc <= valid_until_utc` ve `inventory_as_of_utc <= valid_until_utc` kontrolleri eklenerek varıştan önce süresi dolan teklifler engellenmiştir.
- **Retrospektif Kayma Kontrolü:** Opsiyonel `event_date=None` parametresi eklendi; verildiğinde `inventory_as_of_utc >= event_date` zorunlu tutulur.
- **Servis Verilebilirlik:** Girdi tablosunda `condition` sütunu yer alıyorsa yalnızca servis verilebilir parçalar aday olarak döndürülür.

---

## 4. Gerçek Veri Test Sonuçları (`pytest`, Sıfır Sentetik Veri)

`tests/test_aerostock_final_validation.py` dosyasındaki tüm sentetik test verileri kaldırılmıştır. Gerçek operasyonel lojistik/transfer veri seti kamuya açık kaynaklarda bulunmadığından sentetik veri üretilmemiş ve ilgili test **eksik test (`SKIPPED`)** olarak bırakılmıştır.

Çalıştırılan komut ve gerçek terminal çıktısı:
```powershell
$env:PYTHONPATH="."; python -m pytest --ignore=tests/test_app.py -v
---

## 5. QA Entegrasyon Güncellemesi: Gerçek FAA Kayıtları ve Temizlenmiş Aday Havuzu Doğrulaması

- **Entegrasyon Dalı:** `fix/qa-final-fixes` (Mevcut **PR #4**; `main` dalına merge/deploy yapılmamıştır).
- **Sentetik Test Temizliği (`tests/test_aerostock.py`):**
  - `main` dalından gelen `tests/test_aerostock.py` içindeki sentetik parça numaraları (`PN-100`, `CP-1`, `PN-1`) tamamen kaldırılmıştır.
  - Yerine gerçek FAA SDR kayıtlarından oluşan `tests/fixtures/real_sdr_qa002.csv` (`11` gerçek `SDR-2023.full.csv` kaydı; `N1262075`, `DHE1141`, `5284`, `62679000`, `38007081`, `76217000` ve gerçek `UNKNOWN`, `UKNKNOWN`, `NOTREPORTED`, `UNKNOW`, `UNK`, `UKN` placeholder kayıtları) ile `57.426` satırlık gerçek `data/raw/SDR-2026.csv` testleri eklenmiştir.
- **Temizlenmiş Parça Adayı Havuzu ve Envanter Eşleştirmesi:**
  - `full_stock_candidates.csv` (`21.416` ham satır) içindeki placeholder/gürültü kayıtları ayıklanarak (`21.163`–`21.226` temizlenmiş parça adayı) ICCJET (`35.212` kayıt) üzerinde eşleştirme yeniden doğrulanmıştır:
    - **Katalog Eşleşmesi (`catalog_matched`):** `384` satır (`70` benzersiz parça)
    - **Operasyonel Stok Uygunluğu (`operational_stock_eligible`):** `256` uygun (`True`), `128` servis dışı/sertifikasız elenen (`False`)
    - **Optimizasyon Hazırlığı (`optimization_ready`):** `False` (`0 / 384`)
- **Tam Regresyon Test Çıktısı (`pytest`):**
  - `tests/test_aeroslot.py::test_observed_bts_turnaround` — `PASSED`
  - `tests/test_aerostock.py::test_analyze_parts_real_faa_fixture` — `PASSED`
  - `tests/test_aerostock.py::test_analyze_parts_real_faa_placeholders_treated_as_missing` — `PASSED`
  - `tests/test_aerostock.py::test_analyze_parts_real_sdr_2026_full` — `PASSED`
  - `tests/test_aerostock.py::test_analyze_parts_missing_required_columns_raises` — `PASSED`
  - `tests/test_aerostock_final_validation.py::test_real_sdr_2026_schema_and_counts` — `PASSED`
  - `tests/test_aerostock_final_validation.py::test_real_iccjet_and_candidates_inventory_match` — `PASSED`
  - `tests/test_aerostock_final_validation.py::test_real_logistics_transfer_dataset` — `SKIPPED` (gerçek operasyonel lojistik veri seti bulunmadığından sentetik veri üretilmedi)
  - `tests/test_optimization_gate.py::test_no_verified_tasks` — `PASSED`
  - **Özet:** **8 passed, 1 skipped** (ortamda `streamlit` ve `scikit-learn` kurulu olmadığından UI/TF-IDF modül testleri hariç tüm çekirdek ve gerçek veri testleri sıfır hatayla geçmiştir).