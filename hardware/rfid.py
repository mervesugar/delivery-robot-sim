import time
import config

GECERLI_SEHIRLER = ["IST", "ANK", "IZM", "BUR", "ADA"]

class RFID:
    def __init__(self):
        print("[RFID] RC522 modülü başlatıldı (SPI)")

    def oku(self):
        time.sleep(0.3)
        if config.KOLİ_HAVUZU:
            return config.KOLİ_HAVUZU.pop(0)
        return None

    def oku_3_deneme(self, oled=None):
        MAX_DENEME = 3

        for deneme in range(1, MAX_DENEME + 1):
            print(f"  [RFID] Deneme {deneme}/{MAX_DENEME}...")

            if oled:
                oled.temizle()
                oled.yaz("RFID Okuma", 0)
                oled.yaz(f"Deneme: {deneme}/3", 1)
                oled.goster()

            if not config.KOLİ_HAVUZU:
                print("  [RFID] Havuz bitti")
                return None

            sonuc = self.oku()

            if sonuc in GECERLI_SEHIRLER:
                print(f"  [RFID] Okundu → {sonuc}")
                if oled:
                    oled.temizle()
                    oled.yaz("Sehir Bulundu!", 0)
                    oled.yaz(sonuc, 1)
                    oled.goster()
                return sonuc
            else:
                print(f"  [RFID] Geçersiz ID")
                if oled:
                    oled.temizle()
                    oled.yaz("HATA!", 0)
                    oled.yaz("Koli atlandi", 1)
                    oled.goster()
                return None

        print("  [RFID] 3 denemede okunamadı → koli atlanıyor")
        return None