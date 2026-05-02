# =============================================================
# OLED EKRAN SIMÜLATÖRÜ
# Gerçek donanımda: SSD1306 kütüphanesi kullanılır
# Deneyap Kart v2 bağlantısı:
#   SCL → pin 20 (D10)
#   SDA → pin 21 (D10)
#   VCC → 3.3V
#   GND → GND
# Simülasyonda: terminale yazdırıyoruz
# Gerçeğe geçince: sadece bu dosyayı değiştir, main.py'e dokunma
# =============================================================

class OLED:
    def __init__(self):
        # Gerçekte: I2C bağlantısı kurulur, ekran başlatılır
        # Simülasyonda: sadece hazır olduğunu söylüyoruz
        self.satirlar = []
        print("[OLED] Ekran başlatıldı (128x64)")

    def yaz(self, metin, satir=0):
        # Gerçekte: ekranın belirli koordinatına piksel piksel yazar
        # Simülasyonda: terminale yazdırıyoruz
        while len(self.satirlar) <= satir:
            self.satirlar.append("")
        self.satirlar[satir] = metin

    def goster(self):
        # Gerçekte: buffer'daki veriyi fiziksel ekrana gönderir
        # Simülasyonda: çerçeve içinde gösteriyoruz
        print("\n┌─────────────────┐")
        for satir in self.satirlar:
            print(f"│ {satir:<15} │")
        print("└─────────────────┘")

    def temizle(self):
        # Gerçekte: ekranı komple siler
        self.satirlar = []
        print("[OLED] Ekran temizlendi")