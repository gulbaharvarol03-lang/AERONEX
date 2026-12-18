# AERONEX genel sistem ve canlıya hazırlık QA raporu

**Rapor tarihi (UTC):** 2026-12-18
**Repository:** `gulbaharvarol03-lang/AERONEX`
**Dal:** `fix/aeroslot-time-validation`
**Test edilen commit:** `695618093e58905c4f3ad12bd008b6e14d9d7270`
**Commit tarihi:** `2026-12-19T01:18:48+03:00`

## 1. Özet ve karar

**Karar: KOŞULLU HAZIR — şu an canlıya alınmamalı.**

Gerçek veriyle ana hesaplamalar ve bağımsız doğrulamalar başarılıdır. Ancak AeroStock analiz sonucunun başka bir modül analizi sonrası Streamlit rerun'unda kaybolması, placeholder parça kimliklerinin aday olarak geçmesi ve refresh senaryosunda yüklenen verinin kaybolması giderilmeden üretim onayı verilmemelidir.

| Bulgu düzeyi | Sayı |
|---|---:|
| Kritik | 0 |
| Yüksek (mevcut dalda) | 1 |
| Orta | 3 |
| Düşük | 6 |
| Ayrıca Python 3.14'e özgü yüksek OR-Tools kaydı | 1 |

Ana başarılı sonuçlar:

- Temiz Python **3.11.9** sanal ortamında tüm ana paketler ve OR-Tools CP-SAT native solver çalışır.
- AeroRepeat tam gerçek korpusta **68.972** sonuç üretir; bağımsız yeniden hesaplama bayt bayt aynıdır.
- AeroStock gerçek SDR özeti ve gruplama tabloları bağımsız pandas hesaplamasıyla eşleşir.
- AeroSlot gerçek BTS çıktısı **556.335** aralık üretir; tarayıcı CSV'si CLI çıktısıyla bayt bayt aynıdır.
- Gerçek Chromium'da upload, analiz, sekme ve indirme akışları çalıştırılmıştır.

## 2. Test ortamı

| Alan | Değer |
|---|---|
| Python | `Python 3.11.9` |
| Venv | `/tmp/aeronex-system-qa.EDhb1k/.venv-qa` |
| Venv Python | `/tmp/aeronex-system-qa.EDhb1k/.venv-qa/Scripts/python.exe` |
| Temizlik | `include-system-site-packages = false`; `sys.prefix != sys.base_prefix` |
| İşletim sistemi | Windows 10/11, MINGW64, `x86_64` |
| Tarayıcı | Gerçek Chromium `160.0.8195.19`, headless |
| Streamlit | `http://localhost:8766`, sağlık kontrolü `ok` |
| Test tarihi | `2026-12-18 UTC` |

Kanıt:

```text
py -3.11 --version
Python 3.11.9

.venv-qa/Scripts/python.exe --version
Python 3.11.9

pyvenv.cfg:
include-system-site-packages = false
version = 3.11.9
```

## 3. Bağımlılık kurulumu

### Kurulum çıktıları

- İlk deneme: `files.pythonhosted.org` bağlantısında `ReadTimeout`, `PIP_EXIT=2`, süre **42 saniye**.
- Retry (`--timeout 120 --retries 5`): **başarılı**, `PIP_RETRY_EXIT=0`, süre **551 saniye**.
- Tam loglar: `/tmp/aeronex-system-qa.EDhb1k/logs/pip-install.log` ve `pip-install-retry.log`.
- `pip check`: `No broken requirements found.`
- `pip freeze`: `/tmp/aeronex-system-qa.EDhb1k/logs/pip-freeze.log`.
- Playwright test için ayrıca temiz venv'e kuruldu; `requirements.txt` değiştirilmedi.

### Sürüm sabitlemeleri

`requirements.txt` içinde hiçbir doğrudan paket için `==` sabitlemesi yoktur. `tzdata` tamamen sabitlemesizdir; diğer paketler aralık belirtir:

```text
streamlit>=1.40,<2
pandas>=2.2,<3
plotly>=5.24,<7
pytest>=8,<10
scikit-learn>=1.5,<2
numpy>=1.26,<3
ortools>=9.10,<10
tzdata
```

Analiz: `/tmp/aeronex-system-qa.EDhb1k/logs/requirements-analysis.log`.

### Import kontrolleri

```text
IMPORT_OK streamlit version=1.68.0
IMPORT_OK pandas version=2.3.3
IMPORT_OK plotly version=6.9.0
IMPORT_OK pytest version=9.2.0
IMPORT_OK sklearn version=1.9.1
IMPORT_OK numpy version=2.4.6
IMPORT_OK ortools version=9.15.6755
IMPORT_OK tzdata version=2026.6
IMPORT_OK ortools.sat.python.cp_model
```

Log: `/tmp/aeronex-system-qa.EDhb1k/logs/import-main.log`.

## 4. OR-Tools analizi

### Mevcut temiz ortamda sonuç

Python 3.11.9 + `ortools 9.15.6755` + `numpy 2.4.6` + `protobuf 6.33.6` kombinasyonunda:

```text
IMPORT_OK ortools version=9.15.6755
IMPORT_OK ortools.sat.python.cp_model
SOLVER_STATUS OPTIMAL
ORTOOLS_NATIVE_SMOKE=PASS
```

`pip check` çakışma bildirmiyor. `pip index versions ortools` en son `9.15.6755` sürümünü listeliyor. Wheel meta verisi:

```text
Requires-Python: >= 3.9
Requires-Dist: numpy (>=2.0.2)
Requires-Dist: protobuf (<6.34,>=6.33.1)
```

Windows `win_amd64` için hem `cp311` hem `cp314` wheel'ları indirilebilir durumdadır; loglar `logs/wheel-download-311.log` ve `wheel-download-314.log` altındadır.

### Önceki Python 3.14 hatası

Önceki QA oturumunda Python **3.14.6** ortamında OR-Tools importu şu hatayı vermişti:

```text
OSError: [WinError 127] Belirtilen yordam bulunamadı
File ".../ortools/__init__.py", line 72, in _load_ortools_libs
  WinDLL(dll_path)
File ".../ctypes/__init__.py", line 433, in __init__
```

Bu hata **gerekli temiz Python 3.11 ortamında yeniden üretilemedi**. Aynı/benzer numpy ve protobuf sürümleri Python 3.11'de native solver ile çalışmaktadır; dolayısıyla paket resolver çakışması yerine Python 3.14 native wheel/ABI veya Windows DLL yükleme uyumsuzluğu en olası neden olarak değerlendirilmelidir. Hatanın tam DLL/prosedür düzeyi kök nedeni Windows debug araçları olmadan kesinleştirilememiştir.

### Önerilen çözüm (uygulanmadı)

1. Repo'nun önerdiği **Python 3.11** kullanın.
2. Test edilen `ortools==9.15.6755`, `numpy==2.4.6`, `protobuf==6.33.6` kombinasyonunu bilinen iyi sürüm olarak sabitleyin ve CI'da native solver smoke testi ekleyin.
3. Python 3.14 zorunluysa farklı OR-Tools build/sürümü ile ayrı bir matris testi yapın; `WinDLL` ile yüklenen DLL'yi ve eksik prosedürü ayrıca teşhis edin.
4. Kod tarafında API değişikliği kanıtı yoktur; `modules/slot_optimizer.py:13-27` CP-SAT çağrıları Python 3.11'de çalışmaktadır.

## 5. Gerçek veri kaynakları ve ön işleme

### FAA SDR

Repo belgeleri AeroRepeat ve AeroStock için FAA SDR'i işaret ediyor (`data/README.md`, `docs/user_guide.md`). Resmî indirme sayfasından doğrudan CSV bağlantıları kullanıldı:

| Dosya | Satır | Sütun | SHA-256 |
|---|---:|---:|---|
| SDR-2023 | 62.691 | 76 | `c69fb743a24512fa08d568fb9e88a998a8a13387735fd4f761ed32d1067404ef` |
| SDR-2024 | 66.082 | 76 | `9004ac7663c395679b5e7e7b08cbdffd78d7a23b8fb257eedf6f53340ffac6ba` |
| SDR-2025 | 67.655 | 76 | `b66cd12ec29fe0420fd5fb76435d865ef2195637c41ba9837021d3f30278e4a4` |
| SDR-2026 | 57.426 | 76 | `0e41be240dfd7b09812ad80f3a0b85f97035c86ec341559d04394edfeee25020` |

URL kalıbı: `https://external.apic4e.faa.gov/sdrs/retrieve/SDR-<yıl>.csv`.

2023–2025 hash'leri `data/reference/sdr_snapshot_manifest.csv` ile eşleşir. 2026 dosyası güncel snapshot'tır; manifest'teki `57.021` satır yerine `57.426` satır içerir ve hash'i farklıdır. Eksik indirilen kısmi dosyalar test girdisi olarak kullanılmadı; tam dosyalar tek bağlantıyla indirildi.

### BTS

- URL: `https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_12.zip`
- ZIP SHA-256: `a2af96d186bc9997fef47382b8589198281c9a722286d88f30032af8ee7dcd0f`
- CSV: **582.304 satır, 110 sütun**.

Ayrıntılı provenance: `/tmp/aeronex-system-qa.EDhb1k/logs/data-provenance.log`.

### Preprocess

Dört gerçek FAA dosyası `core/preprocess.py` ile işlendi; süre **8 saniye**:

```json
{
  "rows": 253854,
  "identity_complete": 252144,
  "invalid_event_date": 0,
  "invalid_submission": 0,
  "negative_lag": 65,
  "duplicate_report_rows": 0,
  "temporal_eligible": 253789,
  "recurrence_eligible": 252088
}
```

İşlenmiş dosya SHA-256: `9d49567a0d2149064f4de3a1329df2ba954020020b8047793dceda82c9cda945`.

## 6. Modül test sonuçları

### AeroRepeat

- Girdi: işlenmiş gerçek FAA SDR, **253.854 satır**.
- Süre: **34 saniye**.
- Çıktı: **68.972 satır**, 5 sütun.
- Yıl dağılımı: 2024 `23.390`, 2025 `24.211`, 2026 `21.371`.
- Çıktı SHA-256: `fe29144fb6411b7ce075e0fd73547e261cdfebf82a6384ad5877ac60f00d44c5`.
- Bağımsız pandas/sklearn yeniden hesaplaması: **34 saniye**, aynı satır sayısı ve **bayt bayt aynı SHA-256**.
- `stock_link`: **45 saniye**, **21.479** parça adayı; bağımsız karşılaştırma aynı.

Loglar: `logs/aerorepeat-module.log`, `logs/aerorepeat-independent.log`, `logs/stock-link.log`, `logs/stock-link-independent.log`.

### AeroStock

Gerçek `SDR-2023.full.csv` (**62.691 × 76**) ile:

- Süre: **0,777 saniye**.
- `part_present=21.885`, `part_missing=40.806`, `part_pct=34.91`.
- `comp_present=739`, `comp_missing=61.952`, `comp_pct=1.18`.
- `either_present=22.105`, `both_present=519`.
- `unique_parts=9.396`, `unique_components=425`.
- Grup sayısı: parça `13.634`, bileşen `515`.
- Bağımsız pandas özeti ve her iki gruplama tablosu: **PASS**.

Büyük girdi testi: işlenmiş **253.854 satır** ile AeroStock **4,334 saniyede** tamamlandı; `part_present=91.465`, `comp_present=2.850`, `unique_parts=29.924`, `unique_components=1.392`.

Loglar: `logs/aerostock-module.log`, `logs/aerostock-independent.log`, `logs/edge-cases.log`.

### AeroSlot

Gerçek BTS ile güncel commit:

```text
raw_rows=582304
completed_rows=571924
invalid_time_rows=2
eligible_rows=571728
pair_count=556335
unique_aircraft=5680
mean_ground_min=234.14
median_ground_min=73.0
min_ground_min=9.0
max_ground_min=42798.0
```

Süre **15 saniye**; çıktı SHA-256 `f84357d8401a5e65a71413a51d013f87c9c9b43220dbcd376512b60ccc15403e`.

## 7. Uç durum testleri

Log: `/tmp/aeronex-system-qa.EDhb1k/logs/edge-cases.log`.

| Senaryo | Gerçekleşen | Değerlendirme |
|---|---|---|
| Gerçek şemalı boş AeroStock girdisi | Sıfır özet ve boş gruplar, hata yok | Geçti |
| Gerçek şemalı boş AeroRepeat girdisi | `ValueError: empty vocabulary` (`modules/aerorepeat.py:18`) | Hata yakalanıyor ama boş girdi yönetimi eksik |
| İki gerçek satırın bellekte tekrarı ile `stock_link` | `ValueError: Invalid report identifiers` (`modules/stock_link.py:7`) | Doğru reddediyor |
| Ham SDR'i AeroRepeat'e verme | Eksik normalize sütunlar için `ValueError` (`modules/aerorepeat.py:11`) | Beklenen format hatası |
| Timezone CSV'sini AeroStock'a verme | Parça sütunu bulunamadı hatası (`modules/aerostock.py:44`) | Beklenen format hatası |
| Büyük girdi | Tam 253.854 satırlık korpus ve 582.304 satırlık BTS testi tamamlandı | Geçti |

Gerçek korpusta normalize rapor kimliği tekrarı `0` olduğundan doğal duplicate veri yoktu; duplicate olumsuz testi yalnızca iki mevcut gerçek satırın bellekte tekrarıyla yapıldı, yeni değer uydurulmadı.

## 8. Gerçek tarayıcı testleri

Tarayıcı: gerçek Chromium `160.0.8195.19`, headless. Playwright `1.66.1` temiz venv'e kuruldu.

| Modül / senaryo | Beklenen | Gerçekleşen | Durum |
|---|---|---|---|
| İlk açılış | 4 sekme ve 5 dosya yükleyici | 4 sekme; 5 input | Geçti — `01-initial-tabs.png` |
| AeroRepeat upload + analiz | Sonuç ve iki CSV | 68.972 sonuç, 21.479 parça adayı; iki indirme alındı | Geçti — `03-aerorepeat-results.png` |
| AeroStock upload + analiz | Özet JSON ve tablolar | CLI özetiyle aynı değerler | Geçti — `04-aerostock-results.png` |
| AeroStock parça CSV indirme | CSV butonu | Parça analizi için indirme butonu yok | Bulgu — düşük |
| AeroSlot upload + analiz | 556.335 aralık ve CSV | Sonuç ve `intervals.csv` alındı | Geçti — `05-aeroslot-results.png` |
| Genel değerlendirme | Oturum özeti | 68.972 / 21.479 / 556.335 metrikleri | Geçti — `06-overview.png` |
| Sekmeler ileri-geri | Sonuçların korunması | AeroRepeat ve AeroSlot korunuyor; AeroStock basit sekmede korunuyor | Koşullu |
| AeroStock sonra AeroSlot analizi | AeroStock sonucu korunmalı | AeroStock sonucu rerun sonrası kayboluyor; dosya yüklemesi kalıyor | **Başarısız — `09-aerostock-after-other-analysis.png`** |
| Sayfa refresh | Yükleme/sonuçların korunması | Dosya sayısı `1 → 0`, sonuçlar ve CSV butonları kayboldu | **Başarısız — `07-after-refresh.png`, `10-refresh-upload.png`** |
| Konsol/ağ | Hata yok | Pageerror/console error/HTTP >=400 yok; refresh sırasında bir `media/...txt` `net::ERR_ABORTED` kaydı | Düşük gözlem |
| Filtreler | Filtre varsa test | `app.py` içinde filtre widget'ı yok | Test edilecek filtre yok |

AeroStock sonucu basit sekme geçişinde korunmasına rağmen, başka bir analiz nedeniyle rerun olduğunda kaybolmaktadır. `app.py:44-50` sonucu `session_state` yerine yerel değişkende tutmaktadır. Odaklı kanıt: `logs/browser-aerostock-rerun.log`.

## 9. CSV indirme doğrulamaları

Log: `/tmp/aeronex-system-qa.EDhb1k/logs/browser-csv-validation.log`.

| İndirme | Satır × sütun | Kodlama | CLI ile karşılaştırma |
|---|---:|---|---|
| AeroRepeat `repeat.csv` | 68.972 × 5 | UTF-8, BOM yok | **Bayt bayt aynı** |
| AeroRepeat `stock_candidates.csv` | 21.479 × 6 | UTF-8, BOM yok | Tüm sayısal ve metin değerleri aynı; **11.634 satırda `similarity` metin biçimi farklı**, baytlar farklı |
| AeroSlot `intervals.csv` | 556.335 × 16 | UTF-8, BOM yok | **Bayt bayt aynı** |
| AeroStock parça analizi | — | — | İndirme butonu bulunmuyor |

Parça adayı dosyasındaki fark yalnızca float metin serialization'dır; sayısal fark `0` ve diğer alanlar tamamen eşleşir.

## 10. Sentetik veri ve fixture bulguları

Repo testlerinde grep ile `sentetik|synthetic|mock|fake|random|np.random|faker|dummy|sample|example` izleri tarandı.

### `tests/test_aeroslot.py`

```text
tests/test_aeroslot.py:1: from io import StringIO
tests/test_aeroslot.py:7: raw = StringIO("""FlightDate,Tail_Number,...
tests/test_aeroslot.py:8: 2025-12-01,188NV,TYS,PIE,630,618.0,-12.0,808.0,0.0,0.0,110.0
tests/test_aeroslot.py:9: 2025-12-01,188NV,PIE,TYS,901,900.0,-1.0,1039.0,0.0,0.0,99.0
tests/test_aeroslot.py:11: zones = StringIO("airport,timezone\nTYS,America/New_York\nPIE,America/New_York\n")
```

- Dosya sabit iki uçuş satırı ve iki havaalanı saat dilimi eşlemesi içerir.
- Ancak `docs/aeroslot_fixture_provenance.md` bu satırların gerçek BTS gözlemleri olduğunu belirtir.
- Bağımsız gerçek BTS kontrolünde `FlightDate=2025-12-01`, `Tail_Number=188NV` için **6 gerçek uçuş** bulundu; fixture'daki iki satırın değerleri de eşleşti.
- Dolayısıyla bu fixture **sentetik uçuş verisi değil, gerçek BTS alt kümesidir**. Önceki `docs/aeroslot_qa_report_2026-12-18.md:9` ifadesi bu konuda hatalıdır.
- Risk: sabit fixture'ın zamanla eskimesi ve tam gerçek veri coverage'ı yerine iki satırla test yapılması; üretim veri bütünlüğü riski değildir. Dosya değiştirilmedi.

Diğer testler:

- `tests/test_optimization_gate.py:6`: yalnızca boş `pd.DataFrame()` kullanır; sentetik kayıt üretmez.
- `tests/test_app.py`: yalnızca uygulama açılışı/sekmeleri kontrol eder; veri fixture'ı yoktur.
- Testlerde `random`, `np.random`, `faker`, `mock`, `fake` üretimi bulunamadı.

## 11. Hata listesi

| ID | Başlık | Ciddiyet | Yeniden üretme | Beklenen / gerçekleşen | Kanıt |
|---|---|---|---|---|---|
| QA-001 | AeroStock sonucu sonraki rerun'da kayboluyor | **Yüksek** | AeroStock'ta gerçek SDR yükle/analiz et; AeroSlot'ta gerçek BTS analiz et; AeroStock'a dön | Sonuç korunmalı / `part_present` kayboluyor, dosya yüklemesi kalıyor | `browser-aerostock-rerun.log`, `09-aerostock-after-other-analysis.png`, `app.py:44-50` |
| QA-002 | Placeholder parça kimlikleri aday olarak geçiyor | **Orta** | Gerçek 4 yıllık korpusta `stock_link` çalıştır | `UKNKNOWN` ve `UNK` eksik işaretlenmeli / 5 `UKNKNOWN` + 3 `UNK` aday satırı oluşuyor | `stock-link-independent.log`, `modules/stock_link.py:18`, `core/preprocess.py:7` |
| QA-003 | Refresh yüklenen dosyayı ve sonuçları siliyor | **Orta** | Dosya yükle, sayfa refresh et | Yükleme/sonuç korunmalı / dosya `1 → 0`, sonuçlar ve CSV butonları kayboluyor | `browser-refresh-upload.log`, `07-after-refresh.png`, `10-refresh-upload.png` |
| QA-004 | Bağımlılıklar tam sabitlenmemiş | **Orta** | `requirements.txt` ve `pip freeze` karşılaştır | Deterministik kurulum / hiçbir doğrudan `==` pin yok, `tzdata` sabitlemesiz | `requirements-analysis.log`, `pip-freeze.log` |
| QA-005 | Boş AeroRepeat girdisi exception veriyor | **Düşük** | Gerçek processed şemasıyla boş CSV yükle/analiz et | Boş sonuç veya açık hata mesajı / `empty vocabulary` exception | `edge-cases.log`, `modules/aerorepeat.py:18` |
| QA-006 | AeroStock parça analizi CSV indirme sağlamıyor | **Düşük** | AeroStock'ta analiz sonrası indirme butonlarını kontrol et | CSV indirme mevcut olmalı / buton yok | `browser-aerostock.log`, `app.py:41-52` |
| QA-007 | İlk pip kurulumu ağ zaman aşımıyla başarısız oldu | **Düşük** | Temiz venv'de `pip install -r requirements.txt` | Başarılı kurulum / `ReadTimeout`, retry ile başarılı | `pip-install.log`, `pip-install-retry.log` |
| QA-008 | Python 3.14'te OR-Tools native import hatası | **Yüksek (yalnızca Python 3.14 ortamı)** | Önceki Python 3.14.6 ortamında `import ortools` | Native DLL yüklenmeli / `WinError 127`; Python 3.11'de aynı paketlerle PASS | Önceki QA oturum çıktısı, `ortools-investigation.log` |
| QA-009 | Parça adayı CSV'sinde float metin farkı | **Düşük** | Tarayıcı ve CLI `stock_candidates.csv` karşılaştır | Bayt aynı olmalı / 11.634 satır metin biçimi farklı, sayısal değerler aynı | `browser-csv-validation.log` |
| QA-010 | Önceki QA raporu fixture'ı sentetik olarak niteliyor | **Düşük** | `docs/aeroslot_qa_report_2026-12-18.md:9` ile fixture provenance ve BTS karşılaştır | Doğru provenance / gerçek BTS alt kümesi olduğu doğrulandı | `aeroslot_fixture_provenance.md`, BTS kontrol çıktısı |
| QA-011 | Refresh sırasında aborted media isteği | **Düşük** | Tarayıcı network loglarını refresh ile birlikte izle | Hatasız ağ trafiği / bir `media/...txt` `net::ERR_ABORTED`; HTTP >=400 yok | `browser-full.log` |

## 12. Ekran görüntüleri

Dosyalar `docs/screenshots/` altındadır:

- `01-initial-tabs.png`
- `02-aerostock-results.png`
- `03-aerorepeat-results.png`
- `04-aerostock-results.png`
- `05-aeroslot-results.png`
- `06-overview.png`
- `07-after-refresh.png`
- `08-aerostock-after-tab-switch.png`
- `09-aerostock-after-other-analysis.png`
- `10-refresh-upload.png`

## 13. Yapılamayan veya sınırlı testler

1. **Tedarikçi envanteri eşleştirme:** Repo'da doğrulanmış gerçek tedarikçi envanteri CSV'si ve kaynağı bulunmadığından test edilmedi; sentetik envanter kullanılmadı.
2. **Operasyonel optimizer:** Doğrulanmış görev, teknik uygunluk, kapasite ve seçenek verisi bulunmadığından gerçek pozitif atama testi yapılamadı; native OR-Tools smoke testi yapıldı.
3. **OR-Tools eski hata:** Python 3.14'teki önceki `WinError 127` bu görevdeki zorunlu Python 3.11 ortamında yeniden üretilemedi; kök nedenin DLL düzeyi kesinleştirilmedi.
4. **Filtreler:** Arayüzde filtre widget'ı bulunmadığından filtre persistence testi uygulanamadı.
5. **Refresh persistence:** Streamlit'in doğal oturum davranışı nedeniyle yükleme ve sonuçlar korunmuyor; bu bir ürün gereksinimi olarak ayrıca karar verilmelidir.
6. **Tam loglar:** Ham büyük veri ve üretilecek çıktılar repoya eklenmedi; komut logları `/tmp/aeronex-system-qa.EDhb1k/logs/` altındadır.

## 14. Test komut özeti

```text
py -3.11 --version
py -3.11 -m venv .venv-qa
.venv-qa/Scripts/python.exe --version
.venv-qa/Scripts/python.exe -m pip install -r requirements.txt
.venv-qa/Scripts/python.exe -m pip check
.venv-qa/Scripts/python.exe -m pip freeze
.venv-qa/Scripts/python.exe -m pytest -q tests/test_aeroslot.py tests/test_optimization_gate.py tests/test_app.py
.venv-qa/Scripts/python.exe -m modules.aerorepeat ../data/processed_sdr.csv --output ../data/repeat_candidates.csv
.venv-qa/Scripts/python.exe -m modules.stock_link ../data/processed_sdr.csv ../data/repeat_candidates.csv ../data/stock_candidates.csv
.venv-qa/Scripts/python.exe -m modules.aeroslot <gerçek-bts.csv> --timezones data/reference/airport_timezones.csv --output ../data/aeroslot_current.csv
```

**Test suite sonucu:** `3 passed in 3.57s`.

Bu rapor ve `docs/screenshots/` yalnızca yerel QA çıktılarıdır. **Commit, push, main'e merge, PR veya deploy yapılmamıştır.**
