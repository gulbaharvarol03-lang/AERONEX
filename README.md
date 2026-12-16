# AERONEX

**Intelligent Maintenance & Logistics Orchestration**

Burdur Aerothon — yarışma prototipi.

Doğru parça. Doğru uçak. Doğru yer. Doğru zaman.

## Amaç
Bakım kayıtlarındaki tekrarlayan arıza sinyallerini belirleyerek parça lojistiği ve bakım fırsatlarını birlikte değerlendiren karar destek platformu.

## Modüller
- AeroRepeat: anlamsal kayıt eşleştirme ve tekrar analizi.
- AeroStock: uyumlu stok ve transfer seçenekleri.
- AeroSlot: bakım kapasitesi ve zaman aralığı optimizasyonu.

## Kurulum
Python 3.11 önerilir. `pip install -r requirements.txt` ardından `streamlit run app.py`.

## Durum ve sınırlar
Geliştirme aşamasındadır. Gerçek, izlenebilir veriler önceliklidir. Sentetik veri ancak açık ekip onayıyla kullanılabilir. Ayrıntılar: [veri politikası](data/README.md). Sistem kesin arıza teşhisi, uçuşa elverişlilik veya uçuşa devam kararı vermez. Özgünlük ve gerçek dünya performansı henüz doğrulanmamıştır.

## Ekip çalışması
Değişiklikleri feature branch ve pull request üzerinden paylaşın.
