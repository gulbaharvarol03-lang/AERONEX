# AeroStock Veri Kaynakları, Doğrulama ve Analiz Özeti

## 1. Kullanılan Gerçek Veri Kaynağı ve Doğrulama
- **Kaynak:** FAA Service Difficulty Reports (SDR)
- **URL:** https://www.faa.gov/av-info/download_SDR
- **İncelenen Dosya:** `SDR-2026.csv` (yerel `data/raw/` klasöründe tutulur, repoya yüklenmez)
- **Dönem Notu:** 2026 yılı tamamlanmamış takvim yılıdır.
- **Boyut:** 57.426 kayıt, 76 sütun
- **İncelenen Alanlar:** `PartNumber`, `ComponentPartNumber`, `AircraftModel`, `JASCCode`
- **Bilimsel Sınırlar:** Sentetik veri kullanılmamıştır. SDR kayıt adetleri gerçek parça talebi veya depo stok miktarı **değildir**.

## 2. `SDR-2026.csv` Analiz Sonuçları
- **Toplam kayıt:** 57.426
- **`PartNumber` dolu:** 23.420 (%40,78) | **Eksik:** 34.006 | **Benzersiz:** 10.684
- **`ComponentPartNumber` dolu:** 758 (%1,32) | **Eksik:** 56.668 | **Benzersiz:** 473
- **En az biri dolu (`PartNumber` veya `ComponentPartNumber`):** 23.894
- **İkisi birden dolu:** 284

### `PartNumber` için en sık geçen ilk 5 kombinasyon

| AircraftModel | JASCCode | PartNumber | SDR Kayıt Sayısı |
| :--- | :---: | :--- | :---: |
| `CL6002D24` | `5347` | `N1262075` | 164 |
| `A321231` | `3350` | `AD321431` | 110 |
| `A321231` | `5520` | `D5598141100400` | 103 |
| `737824` | `3350` | `ADD71701100` | 62 |
| `7378` | `3350` | `D71702001` | 56 |

### `ComponentPartNumber` için en sık geçen ilk 5 kombinasyon

| AircraftModel | JASCCode | ComponentPartNumber | SDR Kayıt Sayısı |
| :--- | :---: | :--- | :---: |
| `A321231` | `4990` | `38007081` | 16 |
| `172S` | `3211` | `054119813` | 13 |
| `172S` | `3211` | `05411989` | 12 |
| `382G` | `5230` | `3724053` | 10 |
| `382G` | `5522` | `3700185` | 9 |

`ComponentPartNumber` alanı, `PartNumber` alanına kıyasla çok daha düşük doluluk oranına (%1,32) sahiptir. Bu nedenle bileşen parça numarası üzerinden yapılan gruplandırma daha sınırlı sayıda SDR kaydını kapsamaktadır.

## 3. Gerçek Stok, Aktarım Süresi ve Maliyet Verisi Araştırması
Aşağıdaki operasyonel veriler kamuya açık olarak **bulunmamaktadır** (ticari/şirket içi gizli verilerdir):
- Havalimanı bazlı gerçek yedek parça stok seviyeleri
- Tedarik ve transfer (lead time) süreleri
- Gerçek parça birim fiyatları ve acil transfer maliyetleri

Bu nedenle mevcut sürümde sentetik stok/maliyet verisi üretilmemiş; analiz yalnızca gerçek FAA SDR parça kayıtlarıyla sınırlandırılmıştır.