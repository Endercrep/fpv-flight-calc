# Sonuçlar, Datasheet Karşılaştırması ve Model Sınırları

Bu dosya, `T-MOTOR VELOX V2207 V3 1950KV + T-MOTOR T5143S-3 (5.1x4.3x3)` konfigürasyonu için `python betik/denetim.py` çıktısını, ideal momentum modeli ile gerçek tezgâh verisi arasındaki farkı ve modelin sınırlarını özetler.

*Bağımsız çalışmadır, hakem denetiminden geçmemiştir.*

## 1. Baz Konfigürasyon Özeti (650 g AUW, 6S 1300 mAh)

Kullanılan sabitler: %80 kullanılabilir kapasite (`1.04 Ah`), hücre iç direnci `12 mΩ` (`R_pack = 72 mΩ`), yardımcı sistem akımı `0.35 A`, deniz seviyesi hava yoğunluğu `1.225 kg/m³`.

* **Maksimum toplam itki:** `4 × 1572.5 g = 6290.0 g` (`6.29 kg`)
* **Maksimum T/W oranı:** `9.68`
* **Tek motor hover itkisi:** `162.50 g`
* **Çalışma rejimi:** Ekstrapolasyon (`%20` gaz alt sınırı `4 × 224.2 = 896.8 g` olduğu için `650 g` doğrudan ölçüm aralığının altındadır)
* **Tahmini hover gazı:** `%14.5`

| Yöntem | Toplam Akım (A) | Uçuş Süresi (dk) | C-Rate | Hover Sag (V) | Not |
|---|---:|---:|---:|---:|---|
| Doğrusal ekstrapolasyon | 8.93 | 6.99 | 6.87 C | 0.64 | `(0, 0)` – `%20` arası doğrusal (temkinli alt sınır) |
| Momentum (`T^(3/2)`) | 7.65 | 8.15 | 5.89 C | 0.55 | Rölanti kayıplarını ihmal eder (iyimser üst sınır) |

İki yaklaşım arasındaki fark **1.16 dakikadır** (`6.99 – 8.15 dk`). Bu belirsizlik, üreticinin test tablosunda `%20` gaz altında ölçüm bulunmamasından kaynaklanır.

## 2. AUW Taraması (500 g – 950 g, Doğrusal Taban)

| AUW (g) | Rejim | T/W | Hover Gaz (%) | Toplam Akım (A) | Uçuş Süresi (dk) | Hover Sag (V) |
|---:|---|---:|---:|---:|---:|---:|
| 500 | ekstrapolasyon | 12.58 | 11.15 | 6.95 | 8.98 | 0.50 |
| 550 | ekstrapolasyon | 11.44 | 12.27 | 7.61 | 8.20 | 0.55 |
| 600 | ekstrapolasyon | 10.48 | 13.38 | 8.27 | 7.55 | 0.60 |
| 650 | ekstrapolasyon | 9.68 | 14.50 | 8.93 | 6.99 | 0.64 |
| 700 | ekstrapolasyon | 8.99 | 15.61 | 9.59 | 6.51 | 0.69 |
| 750 | ekstrapolasyon | 8.39 | 16.73 | 10.25 | 6.09 | 0.74 |
| 800 | ekstrapolasyon | 7.86 | 17.84 | 10.91 | 5.72 | 0.79 |
| 850 | ekstrapolasyon | 7.40 | 18.96 | 11.57 | 5.39 | 0.83 |
| 900 | interpolasyon | 6.99 | 20.05 | 12.25 | 5.09 | 0.88 |
| 950 | interpolasyon | 6.62 | 20.87 | 13.27 | 4.70 | 0.96 |

![AUW Taraması ve T/W Grafiği](gorsel/tw_ve_ucus_suresi.png)

## 3. Datasheet Sağlaması ve İdeal Momentum Karşılaştırması

Aşağıdaki tabloda `V × I` ile tablodaki `Power` arasındaki en büyük fark `0.94 W`'tır (voltaj ve akımın tek ondalığa yuvarlanmasından kaynaklanır). İdeal momentum gücü (`P_ideal`) sürtünmesiz ve kayıpsız fiziksel alt sınırdır; `eta_tot = P_ideal / Power` oranı toplam sistem verimini gösterir.

| Gaz (%) | Voltaj (V) | Akım (A) | İtki (g) | Ölçülen Güç (W) | V × I (W) | Verim (g/W) | İdeal Güç (W) | Toplam Verim (`eta_tot`) | Etiket |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 20 | 24.0 | 2.7 | 224.2 | 65.7 | 64.80 | 3.41 | 18.15 | 0.276 (%27.6) | girdi (ölçüm) |
| 40 | 23.9 | 8.6 | 530.6 | 204.6 | 205.54 | 2.59 | 66.09 | 0.323 (%32.3) | girdi (ölçüm) |
| 60 | 23.8 | 15.0 | 802.9 | 357.8 | 357.00 | 2.24 | 123.02 | 0.344 (%34.4) | girdi (ölçüm) |
| 80 | 23.7 | 23.9 | 1141.7 | 566.3 | 566.43 | 2.02 | 208.59 | 0.368 (%36.8) | girdi (ölçüm) |
| 100 | 23.4 | 39.9 | 1572.5 | 934.5 | 933.66 | 1.68 | 337.18 | 0.361 (%36.1) | girdi (ölçüm) |

![Teori ve Datasheet Karşılaştırması](gorsel/teori_vs_datasheet.png)

**Ana gözlem:** İdeal momentum teorisi tek başına gerçek elektriksel gücün yaklaşık **2.7 – 3.6 kat** altında kalır. Bunun nedeni ideal diskin pervane profil/uç sürüklenmesini, girdap kayıplarını, motor bakır/demir kayıplarını ve ESC kayıplarını yok saymasıdır. Toplam verim `%80` gaz civarında `%36.8` ile tepe yapar.

## 4. Ne Kadar Güvenilir?

| Kategori | Kapsam |
|---|---|
| **İspatlı (ideal modelde)** | `P_ideal` alt sınırı ve disk alanı / itki dönüşümleri |
| **Ölçülen (tezgâh)** | `%20 – %100` gaz aralığındaki T-Motor V2207 V3 test raporu değerleri (`23.4 – 24.0 V`) |
| **Modele bağlı** | `650 g` hover süresi bandı (`6.99 – 8.15 dk`), `R_cell = 12 mΩ` ve `I_aux = 0.35 A` varsayımları |
| **Belirlenemeyen** | `%20` gaz altındaki gerçek motor/ESC verimi ve bağımsız gerçek uçuş süresi (`sınama` verisi mevcut değil) |

## 5. Modelin Sınırları (İhmal Edilen Faktörler)

* **Aerodinamik ve rüzgâr:** Hesaplar durgun havada, sabit irtifada asılı kalma (hover) içindir; ileri uçuş sürüklenmesi ve rüzgâr yoktur.
* **Agresif uçuş ve PID:** Ani gaz darbeleri, akrobasi ve uçuş kontrolcüsünün dengeleme akımları modele dâhil değildir. Gerçek freestyle uçuşlarda süre bu hover tahmininden belirgin şekilde kısa olur.
* **Pil iç direnci, ısı ve voltaj düşüşü:** `R_cell = 12 mΩ` sabit kabul edilmiştir. Gerçekte iç direnç doluluk oranına (SoC), sıcaklığa ve pilin eskime durumuna göre değişir; ayrıca uçuş boyunca düşen voltaj altında sabit gücü korumak için çekilen akım zamanla artar. Tam gazda (4 motor toplam ~`160 A` mertebesi) doğrusal `I · R` yaklaşımı gerçek kimyasal davranışı temsil etmez.
* **Voltaj eşleşmesi:** Tezgâh verisi `23.4 – 24.0 V` aralığında ölçülmüştür; uçuş hesabı nominal `22.2 V` üzerinden eşdeğer güç kabulüyle ölçeklenmiştir.
* **Doğrulama durumu:** Datasheet tablosu modelin girdisidir; bağımsız bir saha uçuşu veya ikinci bir motor-pervane setiyle (`sınama`) çapraz kontrol henüz eklenmemiştir.
