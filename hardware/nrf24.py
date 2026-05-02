# =============================================================
# NRF24L01 HABERLEŞME SIMÜLATÖRÜ
# Gerçek donanımda: RF24 kütüphanesi kullanılır
# Deneyap Mini v2 bağlantısı (SPI):
#   MOSI → pin 22
#   MISO → pin 21
#   SCK  → pin 20
#   CSN  → pin 11
#   CE   → pin 12
#   VCC  → HARİÇİ 3.3V (Deneyap'ın 3V3 pininden değil!)
#   GND  → pin 13 veya 16
# NOT: VCC ve GND arasına 100µF kapasitör bağla (akım sıçramaları için)
# Simülasyonda: paketleri terminale yazdırıyoruz
# Gerçeğe geçince: sadece bu dosyayı değiştir
# =============================================================

import time
import random

# NRF24 paket formatı (max 32 byte)
# [byte 0] → komut tipi (1=hareket, 2=kol, 3=acil dur)
# [byte 1] → sol palet hızı (0-255)
# [byte 2] → sağ palet hızı (0-255)
# [byte 3] → yön (0=ileri, 1=geri, 2=sol, 3=sağ, 4=dur)
# [byte 4] → kol komutu (0=yok, 1=aç, 2=kapat, 3=yukari, 4=asagi)

KOMUT_HAREKET = 1
KOMUT_KOL = 2
KOMUT_ACIL_DUR = 3

YON_ILERI = 0
YON_GERI = 1
YON_SOL = 2
YON_SAG = 3
YON_DUR = 4

class NRF24:
    def __init__(self, rol="robot"):
        # Gerçekte: SPI başlatılır, CE ve CSN pinleri ayarlanır
        # rol: "robot" (alıcı) veya "kumanda" (verici)
        self.rol = rol
        self.bagli = True
        self.son_paket_zamani = time.time()
        self.kanal = 76  # 125 kanaldan biri, yarışmada değiştirilebilir
        print(f"[NRF24] Modül başlatıldı → rol: {rol}, kanal: {self.kanal}")

    def paket_gonder(self, komut, sol_hiz=0, sag_hiz=0, yon=YON_DUR, kol=0):
        # Gerçekte: 32 byte'lık paket oluşturulur, RF ile gönderilir
        # Simülasyonda: paketi terminale yazdırıyoruz
        paket = [komut, sol_hiz, sag_hiz, yon, kol]
        print(f"  [NRF24] Paket gönderildi → {paket}")
        self.son_paket_zamani = time.time()
        return True

    def paket_al(self):
        # Gerçekte: buffer'da paket var mı kontrol edilir, varsa okunur
        # Simülasyonda: rastgele komut üretiyoruz
        self.son_paket_zamani = time.time()

        # %90 ihtimalle paket geldi diyelim
        if random.random() < 0.90:
            return [KOMUT_HAREKET, 200, 200, YON_ILERI, 0]
        return None

    def baglanti_kontrol(self):
        # Gerçekte: son paketten bu yana geçen süreye bakar
        # Simülasyonda: her zaman bağlı sayıyoruz
        # Gerçek donanımda bu satır kaldırılır!
        self.son_paket_zamani = time.time()  # Simülasyon için
        
        sure = time.time() - self.son_paket_zamani
        if sure > 0.5:
            self.bagli = False
            print(f"  [NRF24] BAĞLANTI KESİLDİ! ({sure:.2f}s)")
        else:
            self.bagli = True
        return self.bagli

    def failsafe(self):
        # Gerçekte: bağlantı kopunca robot güvenli duruma geçer
        # Tüm motorlar durdurulur
        print("  [NRF24] ⚠️  FAİLSAFE DEVREYE GİRDİ → Motorlar durduruluyor")
        return [KOMUT_ACIL_DUR, 0, 0, YON_DUR, 0]