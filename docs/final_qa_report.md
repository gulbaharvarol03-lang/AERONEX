# AERONEX final QA raporu

**Tarih (UTC):** 2026-12-19  
**Repository:** `gulbaharvarol03-lang/AERONEX`  
**Dal:** `fix/qa-final-fixes`  
**Baz dal/commit:** `fix/aeroslot-time-validation` / `6b8f2c10ab271bcefe15930be29740439dd54115`  
**Önceki QA raporunun test commit'i:** `695618093e58905c4f3ad12bd008b6e14d9d7270`  
**Python:** 3.11.9  
**Venv:** repo içinde `.venv-qa`  
Dal fix/qa-final-fixes origin'e normal push ile gönderildi (force push yok). PR, main'e merge ve deploy yapılmadı.

## 1. Özet

| QA-ID | Durum | Kısa gerekçe |
|---|---|---|
| QA-001 | Düzeltildi | AeroStock sonucu `st.session_state` ile korunuyor; başka analiz ve sekme geçişinde korundu, yeni gerçek dosyada temizlendi. |
| QA-002 | Düzeltildi | Gerçek SDR'de gözlemlenen placeholder değerleri ortak kuralla eleniyor; filtre audit'i arayüze yazılıyor; gerçek geçerli kimlikler korundu. |
| QA-004 | Düzeltildi | Doğrudan bağımlılıklar temiz Python 3.11.9 ortamındaki çalışan sürümlerle `==` ile sabitlendi; temiz kurulum, `pip check`, import ve OR-Tools smoke geçti. |
| QA-005 | Düzeltildi | Boş, yalnızca başlıklı ve eksik kolonlu AeroRepeat girdileri Türkçe ve anlaşılır mesajla yönetiliyor; stack trace yok. |
| QA-006 | Düzeltildi | AeroStock özet, parça grubu ve bileşen grubu için ayrı CSV indirme düğmeleri eklendi; üç dosya da UTF-8 BOM'lu ve bağımsız pandas değerleriyle eşleşti. |
| Sayfa yenileme (QA-003) | Yalnızca öneri | Kullanıcı talimatı gereği kalıcı depolama/uygulama değişikliği yapılmadı; karşılaştırma ve öneri bölüm 8'de. |

## 2. Ortam ve gerçek veri kaynakları

- `py -3.11 --version`: `Python 3.11.9`.
- `.venv-qa/Scripts/python.exe --version`: `Python 3.11.9`.
- Pinli temiz kurulum için `.venv-qa` `py -3.11 -m venv --clear .venv-qa` ile yeniden oluşturuldu.
- Tarayıcı: gerçek Chromium `160.0.8195.19`, Playwright `1.66.1`, headless.
- Gerçek BTS Aralık 2025 ZIP SHA-256: `a2af96d186bc9997fef47382b8589198281c9a722286d88f30032af8ee7dcd0f`; CSV 582.304 satır.
- Gerçek FAA SDR dosyaları ve SHA-256:
  - SDR-2023: `c69fb743a24512fa08d568fb9e88a998a8a13387735fd4f761ed32d1067404ef` (62.691 satır)
  - SDR-2024: `9004ac7663c395679b5e7e7b08cbdffd78d7a23b8fb257eedf6f53340ffac6ba` (66.082 satır)
  - SDR-2025: `b66cd12ec29fe0420fd5fb76435d865ef2195637c41ba9837021d3f30278e4a4` (67.655 satır)
  - SDR-2026: `0e41be240dfd7b09812ad80f3a0b85f97035c86ec341559d04394edfeee25020` (57.426 satır)
- Gerçek işlenmiş korpus SHA-256: `9d49567a0d2149064f4de3a1329df2ba954020020b8047793dceda82c9cda945` (253.854 satır).
- Sentetik/elle uydurulmuş veri kullanılmadı. UI testlerinde gerçek SDR/BTS kesitleri, tam korpus regresyonunda ise tam gerçek dosyalar kullanıldı. Fixture kaynak ve satır metadata'sı `tests/fixtures/README.md` içinde.

## 3. QA-001 — AeroStock sonucu rerun'da kaybolmuyordu

**Değişiklik:** `app.py:54-80` AeroStock result'ını `st.session_state["stock_result"]` içinde tutuyor. Dosya digest'i değiştiğinde yalnızca `stock_result` temizleniyor; diğer analizlerin state'ine dokunulmuyor.

**Önce:** Önceki QA raporunda AeroStock sonucu başka AeroSlot analizinden sonra kayboluyordu (`docs/system_validation_report.md`, bölüm 8 ve `docs/screenshots/09-aerostock-after-other-analysis.png`).

**Sonra kanıtı:** Gerçek Chromium akışında:

1. Gerçek SDR kesitiyle AeroStock analizi yapıldı.
2. Gerçek BTS kesitiyle AeroSlot analizi çalıştırıldı.
3. AeroStock sekmesine dönüldüğünde özet ve üç indirme düğmesi korundu: `docs/screenshots_final/04-aerostock-after-other-analysis.png`.
4. Basit sekme geçişlerinde de korundu: `docs/screenshots_final/05-aerostock-after-tab-switch.png`.
5. Farklı gerçek SDR dosyası yüklendiğinde eski sonuç temizlendi: `docs/screenshots_final/06-aerostock-new-input-clears.png`.

Tarayıcı logunda `PAGE_ERRORS []` ve `CONSOLE_ERRORS []` vardı.

## 4. QA-002 — Placeholder parça kimlikleri

### 4.1 Değişiklik

- `modules/part_identifiers.py:11-40`: gerçek dört yıllık SDR'de gözlemlenen placeholder değerlerinin ortak, trim + uppercase tam eşleşme kuralı.
- `modules/aerostock.py:46-58,121-126`: parça ve bileşen kimlikleri temizleniyor; `filter_audit` ile satır/değer sayaçları döndürülüyor.
- `modules/stock_link.py:12-32`: aday üretirken placeholder değerleri eleniyor ve `filtered_placeholder_*` metadata'sı tutuluyor.
- `app.py:45-46,71-74`: filtrelenen satır sayısı kullanıcıya gösteriliyor.
- Kural tam eşleşme olduğu için benzer harfleri içeren geçerli parça numaraları toplu regex ile silinmiyor.

### 4.2 Gerçek veride bulunan değerler

Aşağıdaki sayılar dört gerçek SDR dosyasının ham değerlerinin trim/uppercase normalize edilmiş sıklığıdır. `N/A`, `NAN` ve `NULL` kuralda bulunmasına rağmen bu korpusta gözlemlenmedi.

| Değer | PartNumber | ComponentPartNumber |
|---|---:|---:|
| `(boş)` | 117.728 | 250.993 |
| `NA` | 608 | 2 |
| `NONE` | 117 | — |
| `NOTREPORTED` | 1.035 | — |
| `NOTENTERED` | 248 | — |
| `NOTAVAILABLE` | 6 | — |
| `NOTLISTED` | 1 | — |
| `NOTREPORTE` | 1 | — |
| `UKN` | — | 2 |
| `UKNKNOWN` | 20 | — |
| `UKNKOWN` | 1 | — |
| `UKNNOWN` | 1 | — |
| `UKNOWN` | 9 | — |
| `UNK` | 130 | 3 |
| `UNKJNOWN` | 1 | — |
| `UNKNKOWN` | 3 | — |
| `UNKNNOWN` | 1 | — |
| `UNKNO` | 1 | — |
| `UNKNONWN` | 1 | — |
| `UNKNOW` | 19 | — |
| `UNKNOWM` | 1 | — |
| `UNKNOWN` | 44.053 | 9 |
| `UNKNOWNUNKNOWN` | 3 | — |
| `UNKNWON` | 3 | — |
| `UNKONWN` | 1 | — |
| `UNKOWN` | 14 | — |
| `UNNKNOWN` | 1 | — |
| `UUNKNOWN` | 1 | — |
| `KUNKNOWN` | 1 | — |

### 4.3 Filtrelenen sayılar ve net fark

Arayüzdeki audit, mevcut kuralla placeholder olarak görülen kaynak/aday satırlarını sayar; eski kodun zaten ele aldığı `UNKNOWN` gibi değerleri de kapsayabilir. Bu nedenle audit toplamı, önceki/sonraki çıktı arasındaki **net farkla aynı değildir**.

- `stock_link` tam korpus: önceki 21.479, sonraki 21.226 aday; **253 satır net azalma, 0 satır ekleme**.
- Net azalmanın değer dağılımı: `NOTREPORTED` 210, `NOTAVAILABLE` 8, `UNKNOW` 7, `UNKOWN` 7, `NOTENTERED` 5, `UKNKNOWN` 5, `UNK` 3, `KUNKNOWN` 2, `UKNOWN` 2, `NOTREPORTE` 2, `UNKNOWNUNKNOWN` 1, `UNKNKOWN` 1.
- Mevcut `stock_link` audit'i: 11.644 placeholder adayı (tamamı `PartNumber`).
- AeroStock SDR-2023 audit'i: parça 26.461, bileşen 11 kaynak satırı.
- AeroStock dört yıl audit'i: parça 45.673, bileşen 14 kaynak satırı.
- Gerçek geçerli kimlikler test edildi ve korundu: `N1262075`, `DHE1141`, `5284`, `62679000`, `41310204`, `38007081`, `76217000`.
- Gerçek alt küme testleri: `tests/test_qa_fixes.py:15-40`.

## 5. QA-004 — Python 3.11.9 bağımlılık sabitlemesi

`requirements.txt:1-8` doğrudan bağımlılıkları sabitledi:

```text
streamlit==1.68.0
pandas==2.3.3
plotly==6.9.0
pytest==9.2.0
scikit-learn==1.9.1
numpy==2.4.6
ortools==9.15.6755
tzdata==2026.6
```

Temiz venv'de `pip freeze` ile doğrulanan ve pinlerle eşleşen sürümler bunlardır. Playwright yalnızca tarayıcı testi için ayrıca kuruldu; runtime requirements'a eklenmedi.

Temiz kurulum kontrolleri:

```text
pip check: No broken requirements found.
IMPORT_OK streamlit version=1.68.0
IMPORT_OK pandas version=2.3.3
IMPORT_OK plotly version=6.9.0
IMPORT_OK pytest version=9.2.0
IMPORT_OK scikit-learn version=1.9.1
IMPORT_OK numpy version=2.4.6
IMPORT_OK ortools version=9.15.6755
IMPORT_OK tzdata version=2026.6
ORTOOLS_NATIVE_SMOKE OPTIMAL
REQUIREMENTS_PIN_MATCH=PASS
```

## 6. QA-005 — Boş AeroRepeat girdileri

**Değişiklik:** `modules/aerorepeat.py:11-23` girdi okumasını doğruluyor; `app.py:28-41` hatayı kullanıcı mesajına çeviriyor.

Test edilen gerçek-şema durumları:

| Girdi | Kullanıcı mesajı | Tarayıcı kanıtı |
|---|---|---|
| Boş dosya | `AeroRepeat girdisi boş...` | `docs/screenshots_final/07-aerorepeat-empty.png` |
| Yalnızca gerçek processed SDR başlığı | `...yalnızca başlık içeriyor...` | `docs/screenshots_final/08-aerorepeat-header-only.png` |
| Gerekli kolonları olmayan gerçek ham SDR başlığı | `...gerekli kolonlar eksik...` | `docs/screenshots_final/09-aerorepeat-missing-columns.png` |

Üç senaryoda da uygulama çökmedi, sayfa `Traceback` göstermedi ve page/console hatası oluşmadı.

## 7. QA-006 — AeroStock CSV indirmeleri

**Değişiklik:** `app.py:9-11` UTF-8 BOM (`utf-8-sig`) kodlamasını sağlıyor; `app.py:76-80` üç ayrı indirme düğmesi ekliyor:

- `aerostock_summary.csv`
- `aerostock_by_model_jasc.csv`
- `aerostock_by_model_jasc_component.csv`

BOM, Excel'in UTF-8 ve Türkçe karakterleri doğru yorumlaması için kullanıldı. Gerçek Chromium indirmelerinin üçü de BOM ile alındı. Bağımsız pandas yeniden hesaplaması özet ve her iki grup tablosuyla eşleşti: `BROWSER_CSV_INDEPENDENT_PANDAS_PASS=PASS`.

## 8. Sayfa yenileme sorunu — yalnız öneri

Kalıcı depolama veya `beforeunload` kodu uygulanmadı.

| Seçenek | Gizlilik/KVKK riski | Geliştirme maliyeti | Kullanıcı deneyimi | Değerlendirme |
|---|---|---|---|---|
| Varsayılan davranışı koruyup yenileme öncesi `beforeunload` uyarısı | Düşük; ek kalıcı veri tutulmuyor | Düşük | Uyarı veri kaybını önlemez, yalnızca haberdar eder | Hızlı kısmi önlem |
| Sonuçları indirilebilir dosya olarak öne çıkarmak | Düşük; kullanıcı kendi dosyasını indirir | Düşük–orta | En pratik ve şeffaf | **Öne çıkan öneri** |
| Açık onayla isteğe bağlı oturum kaydetme/yükleme | Yüksek; kullanıcı verisinin yerel/sunucu depolanması KVKK değerlendirmesi gerektirir | Yüksek | En kolay devam etme, ancak en fazla risk | Yalnızca explicit opt-in ve saklama/erişim bilgileriyle sonraki sürüm |

**Öneri:** Varsayılan olarak kalıcı depolama yapmamak, yenileme öncesi uyarıyı ve özellikle BOM'lu CSV indirmelerini öne çıkarmak. İsteğe bağlı oturum dosyası özelliği ancak kullanıcı açıkça onay verirse ve saklama/erişim politikası belgelenirse değerlendirilebilir.

### Önerilen karar

Kalıcı depolama gerektirmeyen, indirme odaklı yaklaşım öne çıkan öneridir: sonuçları CSV olarak indirmeyi öne çıkarmak ve ek olarak yenileme öncesi uyarı göstermek. Bu karar bu PR'da uygulanmamıştır; ayrı bir görev olarak ele alınacaktır.

## 9. Gerçek veri regresyonu

### 9.1 Ana metrikler

| Modül / metrik | Önce | Sonra | Durum |
|---|---:|---:|---|
| AeroSlot `pair_count` (gerçek BTS Aralık 2025) | 556.335 | 556.335 | Aynı; CSV bayt bayt aynı, SHA-256 `f84357d8...` |
| AeroRepeat sonuç satırı (tam gerçek korpus) | 68.972 | 68.972 | Aynı; bayt bayt aynı, SHA-256 `fe29144f...` |
| `stock_link` aday satırı | 21.479 | 21.226 | QA-002: 253 geçersiz aday elendi, eklenen satır 0 |
| AeroStock SDR-2023 `part_present` | 21.885 | 20.871 | QA-002 filtrelemesi |
| AeroStock SDR-2023 `comp_present` | 739 | 735 | QA-002 filtrelemesi |
| AeroStock SDR-2023 `unique_parts` | 9.396 | 9.386 | QA-002 filtrelemesi |
| AeroStock SDR-2023 `unique_components` | 425 | 423 | QA-002 filtrelemesi |
| AeroStock SDR-2023 parça grupları | 13.634 | 13.153 | 481 placeholder grubu kalktı, eklenen grup 0 |
| AeroStock SDR-2023 bileşen grupları | 515 | 511 | 4 placeholder grubu kalktı, eklenen grup 0 |
| AeroStock dört yıl `part_present` | 91.465 | 89.845 | QA-002 filtrelemesi |
| AeroStock dört yıl `comp_present` | 2.850 | 2.845 | QA-002 filtrelemesi |
| AeroStock dört yıl parça grupları | 47.761 | 47.049 | 712 placeholder grubu kalktı, eklenen grup 0 |
| AeroStock dört yıl bileşen grupları | 1.776 | 1.771 | 5 placeholder grubu kalktı, eklenen grup 0 |

AeroStock SDR-2023 özetinin diğer değişen alanları: `part_missing` 40.806 → 41.820, `part_pct` 34.91 → 33.29, `comp_missing` 61.952 → 61.956, `comp_pct` 1.18 → 1.17, `either_present` 22.105 → 21.093, `both_present` 519 → 513. Dört yıl özetinde `part_missing` 162.389 → 164.009, `part_pct` 36.03 → 35.39, `either_present` 92.949 → 91.334, `both_present` 1.366 → 1.356 idi.

Bağımsız pandas doğrulaması SDR-2023 ve dört yıl için özet ile her iki grup CSV'sini geçti. Kaldırılan grupların tam listesi `docs/qa_evidence/aerostock_diff_*.json` dosyalarında; 253 `stock_link` satırının tam listesi repoda tutulmuyor; yerelde `C:\Users\iremd\AERONEX_QA_Raporu\final\` altında `stock_link_removed_rows.csv` dosyasındadır. Eklenen grup/satır yok.

### 9.2 Test suite

- Önceki izin verilen taban: `3 passed`.
- Son durum: **7 passed, 3 deselected**.
- Çalıştırılanlar: mevcut gerçek BTS/app/optimization testleri, yeni QA testleri ve gerçek SDR-2026 şema testi.
- Deselected üç test, mevcut `tests/test_aerostock_final_validation.py` içindeki sentetik fixture'lı inventory/stock-logistics testleridir. Yeni talimatın sentetik veri yasağı nedeniyle çalıştırılmadı ve değiştirilmedi. Gerçek SDR-2026 testi için geçici symlink kullanıldı ve kaldırıldı.

## 10. Tarayıcı testleri ve ekran görüntüleri

Gerçek Chromium `160.0.8195.19` ile şu akışlar geçti:

- AeroStock sonucu başka analiz sonrası korundu.
- AeroStock sonucu basit sekme geçişinde korundu.
- Yeni gerçek girdi eski sonucu temizledi.
- AeroStock üç CSV indirme ve BOM/değer eşleşmesi.
- Boş, başlık-only ve eksik kolonlu AeroRepeat mesajları.
- `PAGE_ERRORS []`, `CONSOLE_ERRORS []`.

Ekran görüntüleri `docs/screenshots_final/` altındadır: `01-initial.png` üzerinden `09-aerorepeat-missing-columns.png`.

## 11. Açık riskler

- Sayfa yenileme kalıcılığı uygulanmadı; bölüm 8'deki öneri bekliyor.
- Placeholder listesi gözlemlenen gerçek SDR değerlerine dayanır; yeni bilinmeyen varyantlar için veri kalitesi izlemi gerekebilir.
- Sentetik fixture'lı üç eski test bu görevde çalıştırılmadı; tam suite yerine izin verilen gerçek-veri suite sonucu raporlandı (gerçek veri kesitleriyle yeniden yazılması ayrı iş olarak önerilir).

## 12. Yapılamayan testler

- Tedarikçi envanteri ve operasyonel optimizer için doğrulanmış gerçek veri bulunmadığından bu testler yapılmadı; native OR-Tools smoke testi yapıldı.
- Tam 253.854 satırlık processed korpusun tarayıcıya yeniden yüklenmesi bu final geçişte yapılmadı; tam korpus modül regresyonu ve gerçek kesitli tarayıcı akışları yapıldı.

## 13. Main ile birleştirme (PR #4 çatışması)

**Çatışan dosya:** `modules/aerostock.py` (yalnızca bu dosyada content conflict). Main'in diğer değişiklikleri yeni dosya olarak eklendi: `docs/aerostock_data.md`, `tests/test_aerostock.py`.

**Çözüm kararı:** Conflict bizim versiyonumuzla (HEAD) çözüldü. `git diff origin/main fix` gösterdi ki main'de olup bizde olmayan bir özellik yok; bizim versiyonumuz main'in implementasyonunu (ComponentPartNumber gruplaması dahil) zaten içeriyor ve üzerine QA-002 filtresi (`clean_part_identifier`) + `filter_audit` ekliyor. Main'in ComponentPartNumber gruplaması korunuyor; QA-001 (`app.py` session_state) ve QA-002 (placeholder filtresi + filtre audit'i) düzeltmeleri korunuyor.

**Filtre sırası:** Placeholder filtresi (`clean_part_identifier`, satır 52-53) ComponentPartNumber/part gruplamasından (satır 88, 97) ÖNCE uygulanıyor — geçersiz kimlikler gruba girmiyor.

**Regresyon sonuçları (gerçek veri, SHA-256 hash'leri rapordakiyle eşleşiyor):** Tüm sayılar önceki QA sonuçlarıyla birebir aynı (regresyon yok):
- AeroStock SDR-2023 (`SDR-2023.full.csv`): rows 62.691, parça grupları 13.153, bileşen grupları 511, unique_parts 9.386, unique_components 423, filter_audit parça 26.461 / bileşen 11.
- AeroRepeat (`processed_sdr.csv`): 68.972 sonuç.
- AeroSlot (BTS Aralık 2025 `2025_12.csv`): 556.335 pairs (raw_rows 582.304).
- stock_link: 21.226 aday (reports 253.854 satır, pairs 68.972 satır).

**Test suite:** `13 passed, 1 skipped, 0 failed`. Test sayısı değişimi: **10 → 14** (merge main'in `tests/test_aerostock.py`'sini — 4 yeni test — ekledi). Önceki «7 passed, 3 deselected» belirli bir alt kümeydi; tam suite 14 test topluyor.

## Git geçmişi notu

- `docs/qa_evidence/stock_link_removed_rows.csv`, `034e235` commit'inde ve `origin/fix/qa-final-fixes` dalında bulunuyor; sonraki commit'ten itibaren Git takibinden çıkarıldı; geçmiş bilinçli olarak yeniden yazılmadı (düşük hassasiyetli, QA-002 ile elenen geçersiz kimlik satırları).
