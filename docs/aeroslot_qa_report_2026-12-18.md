# AeroSlot bağımsız final QA raporu — 2026-12-18

## Kapsam

- Repository: `gulbaharvarol03-lang/AERONEX`
- Dal: `fix/aeroslot-time-validation`
- Test edilen commit: `3f520128d66b3580b6f3e0f28f7533213e0c6185`
- Kapsam: Gerçek BTS Aralık 2025 verisiyle AeroSlot yükleme, analiz, bağımsız pandas karşılaştırması, Streamlit sonuçları ve CSV indirme.
- Sentetik uçuş verisi kullanılmadı. `tests/test_aeroslot.py` sentetik satırlar içerdiğinden bu kısıt nedeniyle çalıştırılmadı.

## Veri kaynağı

| Alan | Değer |
|---|---|
| Kaynak URL | `https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_12.zip` |
| İndirme zamanı (UTC) | `2026-12-18T21:12:17Z` |
| ZIP boyutu | `30.337.431` bayt |
| ZIP SHA-256 | `a2af96d186bc9997fef47382b8589198281c9a722286d88f30032af8ee7dcd0f` |
| İç CSV | `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_12.csv` |
| Açılmış CSV boyutu | `264.519.889` bayt |
| Veri satırı | `582.304` |
| Sütun sayısı | `110` |

ZIP içinde CSV yanında `readme.html` de bulunmaktadır. AeroSlot yalnızca CSV üyesini yükledi.

## Kurulum ve çalıştırma notları

- `gh auth status` başarılıydı.
- İlk Git HTTPS clone denemesi `Recv failure: Connection was reset` ile başarısız oldu; testler GitHub API tarball’ıyla yapıldı. Rapor gönderimi için ayrıca klon başarıyla alındı.
- Ortam Python `3.14.6` idi; README Python 3.11 önermektedir.
- Tam `pip install -r requirements.txt` ağ zaman aşımına uğradı. Testler mevcut paketler ve izole ortamla sürdürüldü; pandas `2.3.3`, Streamlit `1.58.0` kullanıldı.
- `ortools` mevcut Python/Numpy ortamında import sırasında `WinError 127` verdi. AeroSlot’ın boş optimizer yolu bu importu kullanmadığından testler etkilenmedi; dolu optimizer senaryosu test edilmedi.
- Final commit için `tests/test_app.py`: `1 passed in 4.48s`.
- Gerçek `streamlit run app.py` sunucusunun sağlık kontrolü `HTTP/1.1 200 OK` ve `ok` verdi; sunucu testten sonra durduruldu.

## Analiz sonuçları

Final commit CLI süresi yaklaşık `22` saniyeydi. Geçerli ZIP yükleme ve analizde hata/exception oluşmadı.

| Metrik | AeroSlot | Bağımsız pandas |
|---|---:|---:|
| Ham satır | 582.304 | 582.304 |
| Tamamlanan uçuş | 571.924 | 571.924 |
| Benzersiz/taranmış kayıt | 571.924 | 571.924 |
| Geçersiz zaman kaydı | 2 | 2 |
| Uygun uçuş | 571.728 | 571.728 |
| Turnaround sayısı | **556.335** | **556.335** |
| Benzersiz uçak | **5.680** | **5.680** |
| Ortalama yerde kalış | 234,14 dk | 234,14 dk |
| Medyan | 73 dk | 73 dk |
| Minimum | 9 dk | 9 dk |
| Maksimum | 42.798 dk | 42.798 dk |

Bağımsız hesaplama `modules.aeroslot` import edilmeden ham BTS CSV’si üzerinde ayrı pandas kodu ile yapıldı. Tüm audit/summary değerleri ve tüm çıktı hücreleri eşleşti:

```text
FULL_CSV_DATAFRAME_COMPARISON=PASS (all 556335 rows and all columns)
BYTE_CMP_EXIT=0
```

Modül ve bağımsız hesaplamanın CSV SHA-256 değeri:

```text
f84357d8401a5e65a71413a51d013f87c9c9b43220dbcd376512b60ccc15403e
```

Maksimum `42.798` dakika yaklaşık `29,7` gündür; gözlenen veri kapsamı boşluğu olabilir ve onaylı bakım penceresi anlamına gelmez.

## Streamlit ve CSV indirme

Gerçek ZIP Streamlit `AppTest` ile yüklendi ve **“Yerde kalış analizi”** butonu çalıştırıldı:

- Exception sayısı: `0`
- Hata bileşeni sayısı: `0`
- Ekran JSON’u CLI audit JSON’uyla aynı.
- Ekrandaki tablo: `1.000 × 16`; CLI çıktısının ilk 1.000 satırıyla eşleşti.
- İndirilen dosya: `intervals.csv`
- Veri satırı: `556.335`
- Sütun: `16`
- Kodlama: UTF-8, BOM yok
- Boyut: `84.108.198` bayt
- CLI CSV’siyle bayt bayt aynı.

CSV başlıkları:

```text
FL_DATE, TAIL_NUM, ORIGIN, DEST, CRS_DEP_TIME, DEP_TIME,
DEP_DELAY, ARR_TIME, CANCELLED, DIVERTED, ACTUAL_ELAPSED_TIME,
dep_dt, arr_dt, prev_dest, prev_arr_dt, ground_time_min
```

Yeniden çalıştırmada `slot_pairs` (`556.335 × 16`), ZIP digest, sekmeler, yükleyiciler ve indirme butonu korundu. Sekme etiketleri `AeroRepeat`, `AeroStock`, `AeroSlot` idi.

## Uyarılar ve sınırlamalar

Uygulama şu uyarıları gösterdi:

```text
Araştırma prototipi. Yalnızca gerçek kaynak verisi yükleyin.
Operasyonel bakım kararı vermez.

Doğrulanmış görev ve kaynak verisi bulunmadığından
bakım ataması kapalıdır.
```

- Gerçek tarayıcıda sekme tıklanarak geçiş testi yapılamadı; Playwright tarayıcısı bulunmuyordu ve Chromium indirme çok yavaş olduğu için durduruldu. Sekme testi uygulama testi ve state persistence düzeyinde yapıldı.
- AeroSlot’ta ayrıca filtre widget’ı bulunmamaktadır; yalnızca dosya yükleme ve analiz butonu vardır.
- Dal QA sırasında ilerledi; raporlanan sonuçlar commit `3f520128d66b3580b6f3e0f28f7533213e0c6185` için geçerlidir.
- Tam final onay için gerçek tarayıcı sekme testi ve README’ye uygun temiz kurulum önerilir.

## Temel kanıt komutları

```bash
gh auth status
gh api repos/gulbaharvarol03-lang/AERONEX/commits/fix/aeroslot-time-validation
curl -L -o On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_12.zip \
  https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_12.zip
python -m modules.aeroslot data/2025_12.csv \
  --timezones data/reference/airport_timezones.csv \
  --output data/processed/aeroslot.csv
python -m pytest -q tests/test_app.py
curl http://localhost:8765/_stcore/health
```

Bu rapor yalnızca QA dokümandır; kaynak kod değişikliği içermez.
