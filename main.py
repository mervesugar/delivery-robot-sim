# =============================================================
# ANA GÖREV KODU - ROBOLIG 2026
# Bu dosya gerçek donanımda da aynı kalır!
# Sadece hardware/ klasöründeki dosyalar değişir.
#
# GÖREV SIRASI (Akış diyagramına göre):
# 1. Başlat → donanımları hazırla
# 2. Dağıtım merkezine git
# 3. Kamera ile koliyi tespit et → konumuna göre yaklaş
# 4. RFID oku → şehir belirle
# 5. Geçerliyse slota yerleştir (aynı şehir tekrar eklenmesin)
# 6. 5 koli dolunca teslimat fazına geç
# 7. Kasis geçişi → denge kontrol
# 8. Şehirlere teslim et
# 9. Zipline → başlangıca dön
# =============================================================

import time
import config

from hardware.oled import OLED
from hardware.rfid import RFID, GECERLI_SEHIRLER
from hardware.nrf24 import NRF24, KOMUT_HAREKET, KOMUT_ACIL_DUR, YON_ILERI, YON_DUR, YON_SOL, YON_SAG
from hardware.motors import PaletMotor, RobotKol
from hardware.kamera import Kamera

# =============================================================
# BAŞLATMA
# =============================================================
print("=" * 50)
print("  ROBOLİG 2026 - SİSTEM BAŞLATILIYOR")
print("=" * 50)

oled   = OLED()
rfid   = RFID()
nrf    = NRF24(rol="robot")
palet  = PaletMotor()
kol    = RobotKol()
kamera = Kamera()

kasadaki_sehirler = []
MAX_KOLİ = 5

time.sleep(1)

# =============================================================
# GÖREV DÖNGÜSÜ
# =============================================================
print("\n" + "=" * 50)
print("  GÖREV BAŞLIYOR")
print("=" * 50)

koli_no = 0

while len(kasadaki_sehirler) < MAX_KOLİ and config.KOLİ_HAVUZU:
    koli_no += 1
    print(f"\n--- Koli #{koli_no} işleniyor ---")

    # ADIM 1: NRF24 bağlantı kontrol
    if not nrf.baglanti_kontrol():
        print("[ANA] Bağlantı koptu → failsafe!")
        palet.dur()
        nrf.failsafe()
        time.sleep(2)
        continue

    # ADIM 2: Kamera ile koliyi tespit et
    print("\n[ANA] Koli aranıyor...")
    oled.temizle()
    oled.yaz("Koli aranıyor...", 0)
    oled.goster()

    konum, alan = kamera.koli_tespit_et()

    if konum is None:
        print("[ANA] Koli görüntüde yok → sonraki")
        continue

    # ADIM 3: Konuma göre yaklaş
    print(f"[ANA] Koli {konum}'da → yaklaşılıyor")
    oled.temizle()
    oled.yaz(f"Koli: {konum}", 0)
    oled.yaz("Yaklasilıyor...", 1)
    oled.goster()

    if konum == "SOL":
        palet.hareket(100, 200, YON_SOL)
        time.sleep(0.3)
    elif konum == "SAG":
        palet.hareket(200, 100, YON_SAG)
        time.sleep(0.3)

    # Düz ileri git
    palet.hareket(180, 180, YON_ILERI)
    time.sleep(0.5)
    palet.dur()

    # ADIM 4: Kıskaçla kavra
    kol.kiskaç_ac()
    time.sleep(0.3)
    kol.kiskaç_kapat()

    # ADIM 5: RFID oku (3 deneme hakkı)
    print(f"\n[ANA] RFID okunuyor...")
    sehir = rfid.oku_3_deneme(oled=oled)

    # ADIM 6: Geçersizse koliyi bırak
    if sehir is None:
        print("[ANA] Geçersiz koli → bırakılıyor")
        kol.kiskaç_ac()
        continue

    # ADIM 7: Aynı şehir zaten kasada mı?
    if sehir in kasadaki_sehirler:
        print(f"[ANA] {sehir} zaten kasada → atlanıyor")
        kol.kiskaç_ac()
        continue

    # ADIM 8: Slota yerleştir
    kasadaki_sehirler.append(sehir)
    print(f"[ANA] ✓ {sehir} kasaya eklendi → Toplam: {len(kasadaki_sehirler)}/{MAX_KOLİ}")

    oled.temizle()
    oled.yaz(f"Eklendi: {sehir}", 0)
    oled.yaz(f"{len(kasadaki_sehirler)}/{MAX_KOLİ} koli", 1)
    oled.goster()

    time.sleep(0.5)

# =============================================================
# TESLİMAT FAZINA GEÇ
# =============================================================
print("\n" + "=" * 50)
print(f"  {len(kasadaki_sehirler)} KOLİ TAMAM → TESLİMAT BAŞLIYOR")
print("=" * 50)

kol.kasa_sikistir()

for sehir in kasadaki_sehirler:
    print(f"\n[TESLİMAT] Hedef: {sehir}")

    oled.temizle()
    oled.yaz("Teslimat", 0)
    oled.yaz(sehir, 1)
    oled.goster()

    palet.hareket(150, 150, YON_ILERI)
    time.sleep(0.5)
    palet.dur()

    kol.kiskaç_ac()
    print(f"[TESLİMAT] ✓ {sehir} teslim edildi")
    time.sleep(0.3)

# =============================================================
# ZİPLİNE
# =============================================================
print("\n" + "=" * 50)
print("  ZİPLİNE FAZINA GEÇİLİYOR")
print("=" * 50)

oled.temizle()
oled.yaz("Zipline!", 0)
oled.yaz("Kanca hazirlaniyor", 1)
oled.goster()

kol.kanca_cıkar()
time.sleep(1)
kol.kanca_gizle()

# =============================================================
# GÖREV TAMAMLANDI
# =============================================================
print("\n" + "=" * 50)
print("  GÖREV TAMAMLANDI")
print(f"  Teslim edilen şehirler: {kasadaki_sehirler}")
print("=" * 50)

oled.temizle()
oled.yaz("GOREV TAMAM!", 0)
oled.yaz(f"{len(kasadaki_sehirler)} koli", 1)
oled.goster()