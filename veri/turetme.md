# Matematiksel Model ve Fiziksel Türetme

Bu belge, FPV dron itki-ağırlık oranı ($T/W$), asılı kalma (hover) akımı, uçuş süresi ve pil voltaj düşüşü (voltage sag) hesaplamalarında kullanılan denklemleri, SI birim dönüşümlerini ve açık varsayımları içerir.

## 1. Sabitler ve Birim Dönüşümleri

Tüm fiziksel hesaplamalar SI birimlerinde (m, kg, s, N, W, A, V) yapılır; raporlama aşamasında pratik birimlere (g, dk) dönüştürülür.

* Pervane çapı ve disk alanı:
  $$D = D_{\text{in}} \cdot 0.0254 \thinspace [\text{m}], \qquad A = \pi \left(\frac{D}{2}\right)^2 \thinspace [\text{m}^2]$$
  $D_{\text{in}} = 5.1$ için $D = 0.12954\thinspace\text{m}$ ve $A = 0.01318\thinspace\text{m}^2$ bulunur.
* Kütle ve itki dönüşümü:
  $$m_{\text{AUW}} = \frac{m_{\text{AUW, g}}}{1000} \thinspace [\text{kg}], \qquad T = \frac{T_{\text{g}}}{1000} \cdot g \thinspace [\text{N}]$$
  Burada $g = 9.81\thinspace\text{m/s}^2$ ve standart deniz seviyesi hava yoğunluğu $\rho = 1.225\thinspace\text{kg/m}^3$ alınmıştır.

## 2. Hover İtkisi ve İtki-Ağırlık Oranı ($T/W$)

Yatay düzlemde, rüzgârsız ve sabit irtifada asılı kalma durumunda dört motorun toplam itkisi ağırlığı dengeler. Motorlar simetrik kabul edildiğinde tek motora düşen hover itkisi:

$$T_{\text{hover}} = \frac{m_{\text{AUW}} \cdot g}{N_m}$$

Tezgâh verisindeki maksimum tek motor itkisi $T_{\max}$ olmak üzere boyutsuz itki-ağırlık oranı:

$$\frac{T}{W} = \frac{N_m \cdot T_{\max}}{m_{\text{AUW}} \cdot g}$$

## 3. Teorik Hover Gücü (İdeal Momentum / Aktüatör Disk Teorisi)

Sıkıştırılamaz, sürtünmesiz ve pervane diski boyunca tekdüze (uniform) bir akış varsayımıyla, durgun havada $T$ itkisi üretmek için havaya kazandırılan indüklenmiş hız:

$$v_i = \sqrt{\frac{T}{2 \rho A}}$$

Bu akışın gerektirdiği **ideal** mekanik güç (fiziksel alt sınır):

$$P_{\text{ideal}} = T \cdot v_i = \frac{T^{3/2}}{\sqrt{2 \rho A}}$$

Gerçek sistemde pervane profil/uç sürüklenmesi, girdap kayıpları, motor bakır ($I^2 R$) ve demir kayıpları ile ESC anahtarlama kayıpları bulunur. Bu kayıplar tek bir toplam verim katsayısı ($\eta_{\text{tot}}$) ile özetlenir:

$$\eta_{\text{tot}}(T) = \frac{P_{\text{ideal}}(T)}{P_{\text{elec, meas}}(T)}, \qquad P_{\text{elec, teori}} = \frac{P_{\text{ideal}}}{\eta_{\text{ref}}}$$

Teorik modelin datasheet ile doğrulamasında yapay voltaj hatasını önlemek için hesap, tezgâhın test voltajında ($V_{\text{test}}$) yapılır; uçuş süresi tahmininde ise nominal pil voltajı ($V_{\text{nom}}$) kullanılır:

$$I_{\text{teori}} = \frac{P_{\text{elec, teori}}}{V}$$

## 4. Datasheet Tabanlı Tahmin: İnterpolasyon ve Ekstrapolasyon

Test tablosundaki ölçüm noktaları gaz yüzdesine göre %20 ile %100 arasındadır. İstenen $T_{\text{hover}}$ noktasına göre iki rejim tanımlanır (aşağıda $T_{20}$ ve $P_{20}$, %20 gazdaki ölçüm değerlerini gösterir):

1. **İnterpolasyon rejimi ($T_{\text{hover}} \ge T_{20}$):** Ardışık iki ölçüm noktası arasında doğrusal interpolasyon uygulanır (`numpy.interp`).
2. **Ekstrapolasyon rejimi ($T_{\text{hover}} < T_{20}$):** Test verisinin en düşük noktası (224.2 g, %20 gaz) altındaki hafif kalkış ağırlıkları için iki ayrı yaklaşım yan yana hesaplanarak model belirsizliği görünür kılınır:
   * **Doğrusal taban:** (0 g, 0 W, %0) noktası ile %20 ölçüm noktası arasında doğru çizilir.
   * **Momentum ölçeklemeli (güç yasası):** İlk ölçüm noktasından $P \propto T^{3/2}$ ölçeklemesi yapılır:
     $$P_{\text{hover}} = P_{20} \left(\frac{T_{\text{hover}}}{T_{20}}\right)^{3/2}$$
     *(Bu yaklaşım düşük hızlarda sabit motor/ESC rölanti kayıplarını ihmal ettiğinden iyimser alt sınır üretir.)*

Voltaj düzeltmesi: Tezgâhtaki yaklaşık 24.0 V ölçümünün uçuş sırasındaki nominal voltajda ($V_{\text{nom}} = 22.2\thinspace\text{V}$) eşdeğer güç çektiği varsayılırsa:

$$I_{\text{hover, nom}} \approx \frac{P_{\text{hover}}}{V_{\text{nom}}}$$

$$I_{\text{hover, nom}} \approx \frac{P_{\text{hover}}}{V_{\text{nom}}}$$

## 5. Pil Kullanılabilir Kapasitesi, Uçuş Süresi ve C-Rate

Kullanılabilir kapasite ($f_u = 0.80$, `%80` kuralı):

$$Q_{\text{use}} = \frac{C_{\text{mAh}}}{1000} \cdot f_u \thinspace [\text{Ah}]$$

Yardımcı sistemlerin (FC, alıcı, VTX) sabit $I_{\text{aux}}$ tüketimi dâhil toplam akım:

$$I_{\text{total}} = N_m \cdot I_{\text{hover}} + I_{\text{aux}}$$

Sabit hover akımı altında tahmini uçuş süresi (dakika) ve anlık deşarj oranı ($C$-rate):

$$t_{\text{hover}} = \frac{Q_{\text{use}}}{I_{\text{total}}} \cdot 60 \thinspace [\text{dk}], \qquad C_{\text{rate}} = \frac{I_{\text{total}}}{C_{\text{mAh}} / 1000}$$

## 6. Pil Voltaj Düşüşü (Voltage Sag)

Seri bağlı $N_s$ hücreden oluşan pil paketi, toplam omik iç direnci $R_{\text{pack}} = N_s \cdot R_{\text{cell}}$ olan ideal bir gerilim kaynağı ($V_{\text{ocv}}$) olarak modellenir:

$$\Delta V_{\text{sag}} = I_{\text{total}} \cdot R_{\text{pack}}, \qquad V_{\text{load}} = V_{\text{ocv}} - \Delta V_{\text{sag}}$$

Bu doğrusal model, pilin doluluk oranına (SoC), sıcaklığına ve kimyasal kutuplaşma etkilerine bağlı iç direnç değişimini içermez.

## 7. Başlıca Sınırlamalar

* Test verisi statik tezgâhta ve tek yönde rüzgârsız hava akışında alınmıştır; ileri uçuş ve türbülans etkileri yoktur.
* `%20` gaz altındaki hafif AUW değerleri doğrudan ölçülmediği için ekstrapolasyon belirsizliği taşır.
* Agresif manevralar, PID düzeltme darbeleri ve uçuş boyunca azalan pil voltajına bağlı akım artışı zamana bağlı olarak simüle edilmemiştir.
