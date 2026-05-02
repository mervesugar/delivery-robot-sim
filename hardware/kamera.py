# =============================================================
# KAMERA / GÖRÜNTÜ İŞLEME SIMÜLATÖRÜ
# Gerçek donanımda: ESP32-CAM veya Deneyap Kart v2 OV2640
# Simülasyonda: bilgisayardaki fotoğraf üzerinde çalışır
# Gerçeğe geçince: sadece bu dosyayı değiştir
#
# GÖREV: Koli tespiti
# - Kamera görüntüsünü al
# - Kahverengi/karton rengi koli bul
# - Konumunu döndür (sol/orta/sağ)
# =============================================================

import cv2
import numpy as np
import os

class Kamera:
    def __init__(self):
        # Gerçekte: ESP32-CAM WiFi stream bağlantısı kurulur
        # Simülasyonda: test fotoğrafı kullanıyoruz
        self.test_goruntu_yolu = "test_koli.jpg"
        print("[KAMERA] Görüntü işleme modülü başlatıldı (OpenCV)")
        print(f"[KAMERA] Test görseli: {self.test_goruntu_yolu}")

    def goruntu_al(self):
        # Gerçekte: ESP32-CAM'den WiFi üzerinden frame alınır
        # Simülasyonda: dosyadan okuyoruz
        if not os.path.exists(self.test_goruntu_yolu):
            print("[KAMERA] HATA: Test görseli bulunamadı!")
            return None
        
        goruntu = cv2.imread(self.test_goruntu_yolu)
        print("[KAMERA] Görüntü alındı")
        return goruntu

    def koli_tespit_et(self):
        # Kahverengi/karton rengi tespiti (HSV renk uzayı)
        goruntu = self.goruntu_al()
        if goruntu is None:
            return None, None

        # HSV'ye çevir — renk tespiti için daha iyi
        hsv = cv2.cvtColor(goruntu, cv2.COLOR_BGR2HSV)

        # Kahverengi/karton rengi aralığı
        alt_sinir = np.array([8, 100, 100])
        ust_sinir = np.array([18, 220, 160])

        # Maske oluştur — sadece o renkteki pikseller kalır
        maske = cv2.inRange(hsv, alt_sinir, ust_sinir)

        # Konturları bul — her kontur bir nesne
        konturlar, _ = cv2.findContours(
            maske, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        if not konturlar:
            print("[KAMERA] Koli tespit edilemedi")
            return None, None

        # En büyük nesneyi al (koli o olmalı)
        en_buyuk = max(konturlar, key=cv2.contourArea)
        alan = cv2.contourArea(en_buyuk)

        # Çok küçükse gürültü say
        if alan < 1000:
            print(f"[KAMERA] Nesne çok küçük ({alan:.0f}px) → gürültü")
            return None, None

        # Konumunu hesapla
        x, y, w, h = cv2.boundingRect(en_buyuk)
        merkez_x = x + w // 2
        goruntu_genislik = goruntu.shape[1]

        # Konum: sol / orta / sağ
        if merkez_x < goruntu_genislik // 3:
            konum = "SOL"
        elif merkez_x < 2 * goruntu_genislik // 3:
            konum = "ORTA"
        else:
            konum = "SAG"

        print(f"[KAMERA] Koli tespit edildi! Alan: {alan:.0f}px | Konum: {konum}")

        # Sonucu görsele işle ve kaydet
        cv2.rectangle(goruntu, (x, y), (x+w, y+h), (0, 255, 0), 2)
        cv2.putText(goruntu, f"KOLİ - {konum}", (x, y-10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.imwrite("tespit_sonucu.jpg", goruntu)
        print("[KAMERA] Sonuç görseli kaydedildi: tespit_sonucu.jpg")

        return konum, alan