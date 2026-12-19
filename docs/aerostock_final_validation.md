# AeroStock Final Envanter ve Lojistik Doğrulama Raporu

- **Dal (Branch):** `fix/aeroslot-time-validation`
- **İnceleme Tarihi:** 19 Aralık 2026
- **Kapsam:** ICCJET envanter veri kalitesi, FAA SDR eşleştirme doğrulaması, parça kimliği çapraz kontrolü, güvenilir maliyet/lojistik kaynakları, `modules/inventory_match.py` ve `modules/stock_logistics.py` kaynak kod denetimi ve test ayrımı.
- **Kısıtlar:** `app.py`, `requirements.txt`, `modules/inventory_match.py` ve `modules/stock_logistics.py` dosyalarında kod değişikliği yapılmamış; `main` dalına merge gerçekleştirilmemiştir.

---

## Özet Denetim Kontrol Tablosu

| Konu / Bulgu | Sınıflandırma | Durum ve Açıklama |
| :--- | :---: | :--- |
| `stock_logistics.py` içinde `arrival_utc <= valid_until_utc` kontrolü eksik | **Hata** | Tespit edilmiş ve giderilmemiş mantık hatasıdır; geçerlilik süresi varıştan önce dolan teklifler elenmez. |
| `stock_logistics.py` içinde `event_date` kontrolü eksik | **Risk** | Talep olay tarihi ile envanter anlık görüntü tarihi (`inventory_as_of_utc`) arasında retrospektif zaman kayması riski oluşturur. |
| `condition` (servis verilebilirlik) filtresi eksik | **Eksik / Risk** | Hem `inventory_match.py` hem `stock_logistics.py` içinde `Beyond economical repair`, `Repairable`, `In workshop`, `As removed` kayıtları filtrelenmez. |
| Stok rezervasyonu yapılmıyor | **Kısıt / Risk** | `stock_logistics.py` durumsuz (stateless) çalışır; ardışık taleplerde aynı stok kaynağı için rezervasyon kilidi yoktur. |
| `inventory_match.py` miktar (`qty`) kontrolü yapmıyor | **Eksik / Risk** | `qty` sayısal değere dönüştürülmez; `0`, `-5` ve `"CALL"` değerleri eşleşmeden elenmez. |
| Fiziksel parça kimliği doğrulanamıyor | **Risk** | Eşleşme yalnızca ham parça numarası dizesiyle yapılır; üretici (CAGE), açıklama ve uçak modeli kontrolü yoktur. |
| ICCJET envanter CSV dosyası bulunamıyor | **Eksik Veri** | Ham ICCJET CSV dosyası repoda ve yerel ortamda yoktur; sentetik CSV üretilmemiş, 35.212 satırlık eşleşme yeniden çalıştırılmamıştır. |
| Test sonuçları (`pytest` & gerçek SDR) | **Doğrulandı** | Gerçek `SDR-2026.csv` (57.426 satır) ve `fix/aeroslot-time-validation` dalı `pytest` çıktıları (`6 passed in 0.94s`) gerçek terminal çıktılarıyla raporlanmıştır. |

---

## 1. ICCJET Envanter CSV Veri Kalitesi ve Erişilebilirlik Denetimi

### 1.1 Yerel Ortam ve Repo Erişilebilirlik Durumu (**Eksik Veri**)
- Ham **ICCJET** envanter CSV dosyası ne GitHub `fix/aeroslot-time-validation` dalında ne de yerel çalışma ortamında (`data/raw/` veya disk genelinde) bulunmaktadır. Proje veri politikası (`.gitignore` / `data/README.md`) gereği ham tedarikçi CSV dosyası repoya dahil edilmemiştir.
- Ekip tarafından daha önce yerel olarak çalıştırılan ICCJET anlık görüntüsüne ait kayıtlı kanıtlar (`docs/inventory_integration.md` ve `docs/full_stock_integration.md`):
  - **Kayıtlı SHA-256:** `b83bbf97b9bbe2a801b3890237b19ef4c0ba087e9bd7ba0e8caef56fba005916`
  - **Toplam Satır:** 35.212 tedarikçi envanter kaydı
  - **Durum (`Condition`) Dağılımı (önceki tam entegrasyon eşleşmeleri üzerinden):** `New` (174), `As removed` (124), `Inspected` (47), `Repaired` (16), `Overhauled` (11), `Tested` (8), `Repairable` (1), `Beyond economical repair` (1), `In workshop` (1), `Surplus` (1).

### 1.2 Veri Kalitesi ve Operasyonel Geçerlilik Bulguları
- **Ham Dosya Olmadan Yeniden Çalıştırma Yapılmamıştır:** Ham ICCJET CSV dosyası yerel ortamda bulunmadığı için 35.212 satırlık envanter eşleştirmesi bağımsız olarak **yeniden çalıştırılmamıştır** ve eksik envanter dosyası yerine sentetik CSV üretilmemiştir.
- **Servis Dışı Durum (`Condition`) Riski:** Kayıtlı dağılımda `Beyond economical repair`, `Repairable`, `In workshop` ve `As removed` gibi doğrudan uçağa takılamayacak (non-serviceable) kayıtlar bulunmaktadır.
- **Katalog Listesi ≠ Doğrulanmış Stok:** Tedarikçi kataloğunda listelenen miktar bilgisi anlık depo mevcudu, rezerve edilmemiş stok veya uçuşa elverişlilik (airworthiness / FAA Form 8130-3) belgesi anlamına gelmemektedir.

---

## 2. FAA SDR ve Tedarikçi Envanteri Bağımsız Eşleştirme Karşılaştırması

### 2.1 Gerçek `data/raw/SDR-2026.csv` Bağımsız Çalıştırma Sonuçları (`modules/aerostock.py`)
- **İncelenen Gerçek Dosya:** `data/raw/SDR-2026.csv`
- **Yerel SHA-256:** `0e41be240dfd7b09812ad80f3a0b85f97035c86ec341559d04394edfeee25020`
- **Toplam Kayıt / Sütun:** 57.426 kayıt, 76 sütun (2026 tamamlanmamış takvim yılı)
- **`PartNumber`:** 23.420 dolu (%40,78), 34.006 eksik, 10.684 benzersiz
- **`ComponentPartNumber`:** 758 dolu (%1,32), 56.668 eksik, 473 benzersiz
- **En az biri dolu:** 23.894 kayıt | **İkisi birden dolu:** 284 kayıt

### 2.2 Anlık Görüntü (Snapshot) ve Eşleşme Karşılaştırması

| Karşılaştırma Boyutu | Ekip Kayıtlı Sonuç (`sdr_snapshot_manifest.csv` / `inventory_integration.md`) | Bağımsız Doğrulama Durumu | Fark ve Yorum |
| :--- | :--- | :--- | :--- |
| **SDR-2026 Satır / SHA-256** | 57.021 satır (`dc2f39fe...`) | **Gerçek veriyle doğrulandı:** 57.426 satır (`0e41be24...`) | **+405 yeni SDR kaydı** (`PartNumber` +193, `ComponentPartNumber` +5). 2026 canlı takvim yılı olduğu için snapshot farkı mevcuttur. |
| **ICCJET 35.212 Satır Eşleşmesi** | 150 aday → 4 eşleşme (`DHE1141`: 1, `1317`: 3); 21.416 aday → 384 eşleşme | **Yeniden çalıştırılamadı (Eksik Veri)** | Ham ICCJET CSV dosyası yerel ortamda bulunmadığından bağımsız tekrar koşumu yapılmamıştır. |

---

## 3. Eşleşen Parça Numaralarının Fiziksel ve Teknik Tutarlılık İncelemesi

- `modules/inventory_match.py` eşleştirmeyi yalnızca ham `part_identifier == part_number` dizesi üzerinden yapmaktadır.
- Havacılıkta farklı üreticiler (CAGE / OEM kodu farkı) aynı kısa sayısal veya alfasayısal kodu farklı parçalar için kullanabilmektedir. Özellikle **`1317`** gibi yalnızca 4 rakamdan oluşan jenerik tanımlayıcıların yanlarında **üretici adı/CAGE kodu (`Manufacturer`)**, **parça açıklaması (`Description` / NSN)** ve **uygun uçak modeli (`AircraftModel` / IPC referansı)** olmadan aynı fiziksel parçayı ifade ettiği doğrulanamaz.
- Ham ICCJET CSV dosyası erişilebilir olmadığından 70 benzersiz eşleşmenin tamamı için OEM/model bazlı fiziksel özdeşlik doğrulaması **yapılamamıştır**; eşleşmeler yalnızca *aday referans* niteliğindedir.

---

## 4. Gerçek Fiyat, Stok Konumu, Teslimat Süresi ve Transfer Maliyeti Kaynakları

Aşağıdaki kaynaklar güncel resmî sayfalarıyla kontrol edilmiş olup erişim koşulları ve sağladıkları veri kapsamları aşağıda ayrılmıştır:

| Kaynak ve Güncel Bağlantı | Erişim / Lisans Koşulu | Sağladığı Gerçek Veri | Sağlamadığı / Sınırları |
| :--- | :--- | :--- | :--- |
| **ILS (Inventory Locator Service)** — https://www.ilsmart.com/ | **Ticari B2B abonelik** ve yetkili şirket hesabı gerektirir. | Küresel tedarikçi/MRO stok konumları, parça durum kodları (`NE`, `OH`, `SV`, `AR`), listelenen adetler ve RFQ (teklif talebi) kanalı. | Her ilanda sabit fiyat veya kesin kargo transit süresi bulunmaz; satıcı teyidi gerekir. |
| **PartsBase** — https://www.partsbase.com/ | Bazı ürünlere **ücretsiz erişim** sunulmakla birlikte tam alıcı/tedarikçi çözümleri ve RFQ iş akışları **kurumsal hesap / abonelik** gerektirir. | Doğrulanmış tedarikçi listeleri, havacılık parça stok araması ve RFQ özellikleri. | Anlık rezerve edilmemiş gerçek depo mevcudu ve navlun maliyeti tedarikçi dönüşüne bağlıdır. |
| **Boeing Shop (Birleşik Boeing Mağazası)** — https://shop.boeing.com/ *(eski `boeingdistribution.com` 30 Mart 2026 itibarıyla kapatılıp burada birleştirilmiştir)* | **Yetkili müşteri/operatör hesabı** ve ticari erişim gerektirir. | Boeing ve dağıtım ağı parça bulunabilirliği, katalog fiyatı, tahmini teslimat süresi (lead time) ve sipariş takibi. | Yetkisiz dış erişime kapalıdır. |
| **Satair Market (Airbus)** — https://www.satair.com/ | Parça bulunabilirliği, fiyat ve sipariş takibi **kayıtlı kullanıcı erişimine** bağlıdır. | Airbus yedek parça bulunabilirliği, fiyat bilgisi ve sipariş takibi. | Kayıtsız açık erişimde stok ve fiyat görüntülenemez. |
| **DLA WEBFLIS / PubLog** — https://www.dla.mil/Working-With-DLA/Applications/Details/Article/2923764/webflis/ | **Kamuya açık / ücretsiz** resmî katalog bilgisi. | NSN (National Stock Number), CAGE üretici kodu ve parça adı/kimlik eşleştirmesi. | Ticari havayolu anlık stok adedi veya kargo transfer süresi sağlamaz. |
| **IATA Cargo** — https://www.iata.org/en/programs/cargo/ | Sektörel standart ve ticari/üye kargo ekosistemi. | Hava kargo taşıma standartları ve AOG sevkiyat çerçevesi. | Tek başına anlık navlun fiyatı vermez; taşıyıcı API'si (DHL/FedEx) gerekir. |
| **BTS Form 41 Schedule P-5.2** — https://www.transtats.bts.gov/TableInfo.asp?QO_fu146_anzr=Nv4+Pn44vr4+Sv0n0pvny&gnoyr_VQ=FMK | **Kamuya açık / ücretsiz** ABD Ulaştırma Bakanlığı istatistiği. | Havayolu bazlı üç aylık uçak işletme ve bakım giderleri (tarihsel makro veri). | Parça birim fiyatı veya görev bazlı lojistik maliyet **değildir**; optimizasyon katsayısı olarak kullanılmamalıdır. |
| **Airlines for America (A4A) Delay Costs** — https://weather.airlines.org/dataset/u-s-passenger-carrier-delay-costs/ | **Kamuya açık / ücretsiz** özet sektör raporu. | 2025 ortalama doğrudan işletme gecikme maliyeti ($98,41/blok dk); bunun **$18,35/dk** tutarındaki kısmı doğrudan işletme maliyetinin **bakım bileşeni**dir (toplam gecikme maliyeti değildir). | Tarihsel sektör ortalamasıdır; gerçek parça/transfer maliyeti yerine geçmez. |

---

## 5. `modules/inventory_match.py` ve `modules/stock_logistics.py` Kaynak Kod Denetimi

### 5.1 `modules/inventory_match.py` Tam Kaynak Kodu ve Rol Tanımı
> **Modül Konumlandırması:** `modules/inventory_match.py` güvenilir bir stok eşleştirme veya envanter doğrulama modülü **değildir**; yalnızca parça numarası dizesi üzerinden **aday eşleşme üreten** bir yardımcı modüldür.

```python
import pandas as pd
import hashlib
from pathlib import Path

def match_inventory(candidates, inventory):
    required={'part_number','qty','condition'}
    if not required.issubset(inventory.columns):
        raise ValueError('Missing inventory columns')
    if 'part_identifier' not in candidates:
        raise ValueError('Missing candidate identifier')
    inv=inventory.copy()
    c=candidates.copy()
    inv['part_number']=inv.part_number.astype('string').str.strip()
    c['part_identifier']=c.part_identifier.astype('string').str.strip()
    inv=inv[inv.part_number.notna() & inv.part_number.ne('')]
    c=c[c.part_identifier.notna() & c.part_identifier.ne('')]
    result=c.merge(inv,left_on='part_identifier',right_on='part_number',how='inner')
    result['inventory_status']='supplier_listed_only'
    result['optimization_ready']=False
    return result

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(); p.add_argument('candidates'); p.add_argument('inventory'); p.add_argument('output'); a=p.parse_args()
    c=pd.read_csv(a.candidates,dtype=str,keep_default_na=False)
    i=pd.read_csv(a.inventory,dtype=str,keep_default_na=False)
    r=match_inventory(c,i); r.to_csv(a.output,index=False)
    print('inventory_sha256',hashlib.sha256(Path(a.inventory).read_bytes()).hexdigest())
    print('inventory_rows',len(i),'candidate_rows',len(c),'matched_rows',len(r),'optimization_ready',int(r.optimization_ready.sum()))