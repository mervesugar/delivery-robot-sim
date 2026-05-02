# =============================================================
# MOTOR SÜRÜCÜ SIMÜLATÖRÜ
# Gerçek donanımda: PWM sinyalleriyle kontrol edilir
#
# DC PALETLER → BTS7960B motor sürücüsü
#   Sol kanal : 2 motor birlikte (Deneyap Kart PWM pinleri)
#   Sağ kanal : 2 motor birlikte (Deneyap Kart PWM pinleri)
#   Besleme   : 22.5V → 12V buck dönüştürücü
#
# STEP MOTORLAR (Robot Kol) → TB6600 sürücüsü
#   Motor 1.1 : Nema 24 3Nm  → tüm kolu taşır
#   Motor 1.2 : Nema 23 1.5Nm → 2. eksen
#   Motor 2   : Nema 23 1.5Nm → 3. eksen
#   Besleme   : 22.5V (direkt batarya)
#
# SERVO MOTORLAR → PWM (Deneyap Kart)
#   Motor 3 : MG996R  → yüksek tork eklem
#   Motor 4 : MG90S 360° → bilek dönüşü
#   Motor 5 : MG90S → kıskaç
#   Motor 6 : MG90S → kanca
#   Motor 7 : MG90S → kasa sıkıştırma
#   Besleme : 22.5V → 6V buck dönüştürücü
#
# Simülasyonda: PWM değerlerini terminale yazdırıyoruz
# Gerçeğe geçince: sadece bu dosyayı değiştir
# =============================================================

class PaletMotor:
    def __init__(self):
        # Gerçekte: BTS7960B pinleri tanımlanır
        self.sol_hiz = 0
        self.sag_hiz = 0
        print("[PALET] BTS7960B sürücüsü başlatıldı")

    def hareket(self, sol_hiz, sag_hiz, yon):
        # Gerçekte: PWM sinyali gönderilir (0-255 arası)
        # sol ve sağ bağımsız → dönüş bu sayede sağlanır
        self.sol_hiz = sol_hiz
        self.sag_hiz = sag_hiz

        yon_adi = {0: "İLERİ", 1: "GERİ", 2: "SOL", 3: "SAĞ", 4: "DUR"}
        print(f"  [PALET] {yon_adi.get(yon,'?')} → Sol PWM: {sol_hiz} | Sağ PWM: {sag_hiz}")

    def dur(self):
        # Gerçekte: PWM 0'a çekilir, motor fren yapar
        self.sol_hiz = 0
        self.sag_hiz = 0
        print("  [PALET] Durduruldu")


class RobotKol:
    def __init__(self):
        # Gerçekte: her step motor için TB6600 pinleri,
        # her servo için PWM pinleri tanımlanır
        self.eklem_acilari = {
            "1_1": 0,   # Nema 24 3Nm - taban dönüş
            "1_2": 0,   # Nema 23 - 2. eksen
            "2":   0,   # Nema 23 - 3. eksen
            "3":   90,  # MG996R servo
            "4":   0,   # MG90S 360° bilek
            "5":   0,   # MG90S kıskaç
            "6":   0,   # MG90S kanca
            "7":   0,   # MG90S kasa sıkıştırma
        }
        print("[KOL] Robot kol başlatıldı (7 eklem)")

    def eklem_hareket(self, eklem, aci):
        # Gerçekte: step motor için adım hesabı yapılır
        # servo için PWM pulse süresi hesaplanır (500-2500µs)
        self.eklem_acilari[eklem] = aci
        print(f"  [KOL] Eklem {eklem} → {aci}°")

    def kiskaç_ac(self):
        self.eklem_hareket("5", 0)
        print("  [KOL] Kıskaç açıldı")

    def kiskaç_kapat(self):
        self.eklem_hareket("5", 90)
        print("  [KOL] Kıskaç kapatıldı → koli kavrandı")

    def kanca_cıkar(self):
        # Zipline için gizli kanca açılır
        self.eklem_hareket("6", 90)
        print("  [KOL] Kanca çıkarıldı → zipline hazır")

    def kanca_gizle(self):
        self.eklem_hareket("6", 0)
        print("  [KOL] Kanca gizlendi")

    def kasa_sikistir(self):
        # 5 koli kasaya yerleşince sıkıştırma aktif
        self.eklem_hareket("7", 90)
        print("  [KOL] Kasa sıkıştırıcı aktif → koliler sabitlendi")

    def pozisyon_goster(self):
        print(f"  [KOL] Mevcut açılar: {self.eklem_acilari}")