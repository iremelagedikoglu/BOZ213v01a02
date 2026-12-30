
import copy
import csv
import json
import math
import os
import random
import re
import tkinter as tk
from datetime import datetime

LOG_DOSYASI = "algoritmik_dunya_log.csv"
KULLANICI_LOG_DOSYASI = "kullanici_log.csv"
ILERLEME_DOSYASI = "ilerleme.json"
CURSOR = "hand2"
MAKS_ADIM = 10
BASLANGIC_CAN = 3

THEME = {
    "gold": "#facc15",
    "heart": "#f43f5e",
    "primary": "#3b82f6",
    "success": "#10b981",
    "bg_dark": "#0f172a",
}

BIYOM_TEMALARI = {
    "Orman": {"sky": "#bae6fd", "ground": "#86efac", "road": "#fef08a"},
    "Buzul": {"sky": "#e0f2fe", "ground": "#bfdbfe", "road": "#ffffff"},
    "Okyanus": {"sky": "#38bdf8", "ground": "#67e8f9", "road": "#fef9c3"},
    "Çöl": {"sky": "#fed7aa", "ground": "#fde047", "road": "#fef08a"},
    "Uzay": {"sky": "#1e1b4b", "ground": "#312e81", "road": "#c084fc"},
}

SEKIL_ADLARI = {
    "elips": "Elips",
    "dikdortgen": "Dikdörtgen",
    "eskenar_dortgen": "Eşkenar Dörtgen",
    "paralelkenar": "Paralelkenar",
}

# =========================================================================
# HATAYA ÖZEL SORU HAVUZU: (soru, [DOĞRU, yanlış, yanlış], açıklama)
# İlk şık doğrudur; gösterilirken şıklar karıştırılır.
# =========================================================================
HATA_ODAKLI_SORULAR = {
    "Eksik_Baslangic": [
        ("Bir akış şeması hangi standart sembolle başlamak ZORUNDADIR?",
         ["Elips (Başla)", "Dikdörtgen (İşlem)", "Paralelkenar (Veri Girişi)"],
         "Akış şemaları her zaman Elips (Başla) ile başlar."),
        ("Aşağıdakilerden hangisi bir akış şemasının İLK adımı olmalıdır?",
         ["BAŞLA yazan elips", "SAYIYI OKU yazan paralelkenar", "İLERİ YÜRÜ yazan dikdörtgen"],
         "Algoritmanın nereden başladığı BAŞLA elipsiyle belirtilir."),
    ],
    "Eksik_Bitis": [
        ("Akış şemasının tamamlandığını gösteren standart sembol hangisidir?",
         ["Elips (Bitir)", "Dikdörtgen", "Eşkenar Dörtgen"],
         "Akış şemaları mutlaka Elips (Bitir) ile sonlandırılmalıdır."),
        ("Aşağıdakilerden hangisi akış şemasının SON adımı olmalıdır?",
         ["BİTİR yazan elips", "İLERİ YÜRÜ yazan dikdörtgen", "SAYI ÇİFT Mİ? yazan eşkenar dörtgen"],
         "Bitiş belirtilmeyen algoritma tamamlanmış sayılmaz."),
    ],
    "Kosulda_Yanlis_Geometri": [
        ("'Sayı çift mi?' gibi EVET/HAYIR kararları hangi şekille gösterilir?",
         ["Eşkenar Dörtgen (Karar)", "Dikdörtgen (İşlem)", "Elips"],
         "Karar ve koşul adımları daima Eşkenar Dörtgen içine yazılır."),
        ("Bir şeklin içinde iki çıkış yolu (EVET ve HAYIR) varsa bu şekil hangisidir?",
         ["Eşkenar Dörtgen", "Dikdörtgen", "Paralelkenar"],
         "Dallanma yapan tek şekil Eşkenar Dörtgendir."),
    ],
    "Girdide_Yanlis_Geometri": [
        ("Klavyeden veya sensörden veri okunduğunu gösteren şekil hangisidir?",
         ["Paralelkenar (Veri Girişi)", "Elips", "Dikdörtgen"],
         "Dışarıdan veri veya sensör girdisi almak için Paralelkenar kullanılır."),
        ("'Yoğunluğu Ölç' adımı hangi şekille çizilmelidir?",
         ["Paralelkenar", "Dikdörtgen", "Eşkenar Dörtgen"],
         "Ölçüm ve okuma işlemleri veri girişidir, Paralelkenar ile gösterilir."),
    ],
    "Eylemde_Yanlis_Geometri": [
        ("'Sağa Dön', 'İleri Yürü' gibi hareket ve işlem adımları hangi şekle yazılır?",
         ["Dikdörtgen (İşlem)", "Eşkenar Dörtgen (Karar)", "Paralelkenar"],
         "Her türlü işlem ve hareket Dikdörtgen ile modellenir."),
        ("'Isı Ver' adımı hangi şekille gösterilir?",
         ["Dikdörtgen", "Elips", "Eşkenar Dörtgen"],
         "Bir işlem yapan adımlar Dikdörtgen ile gösterilir."),
    ],
    "Yanlis_Dal_Secimi": [
        ("Karar bloğundaki koşul sağlandığında algoritma hangi kolu izler?",
         ["EVET kolu", "HAYIR kolu", "Her iki kolu birden"],
         "Koşul gerçekleştiğinde algoritma EVET kolunu takip eder."),
        ("Sayı 24 ise 'Sayı çift mi?' sorusunun cevabı nedir ve hangi kol izlenir?",
         ["EVET, EVET kolu", "HAYIR, HAYIR kolu", "EVET, HAYIR kolu"],
         "24 çift sayıdır; koşul doğru olduğu için EVET kolu izlenir."),
    ],
    "Mantiksal_Sira_Hatasi": [
        ("Algoritmanın en temel özelliği aşağıdakilerden hangisidir?",
         ["Problemi mantıklı, sıralı ve eksiksiz adımlarla çözmek",
          "Adımların rastgele dizilmesi",
          "Yalnızca tek bir şekil türü kullanmak"],
         "Algoritma, işlemlerin mantıklı ve kesin bir sırayla uygulanmasıdır."),
        ("Adımlar yanlış sırada verilirse ne olur?",
         ["Algoritma hedefe ulaşamaz", "Sıranın önemi yoktur", "Algoritma kendini düzeltir"],
         "Algoritmada adımların sırası sonucu doğrudan etkiler."),
    ],
}

HATA_ADLARI = {
    "Eksik_Baslangic": "Başlangıç sembolü",
    "Eksik_Bitis": "Bitiş sembolü",
    "Kosulda_Yanlis_Geometri": "Karar şekli",
    "Girdide_Yanlis_Geometri": "Veri girişi şekli",
    "Eylemde_Yanlis_Geometri": "İşlem şekli",
    "Yanlis_Dal_Secimi": "EVET/HAYIR dalı",
    "Mantiksal_Sira_Hatasi": "Adım sırası",
}

# Havuz girdisi: (metin, GÖSTERİLEN şekil, DOĞRU şekil)
# Gösterilen ≠ doğru olanlar bilinçli "tuzak" bloklardır.
SEVIYELER = [
    {
        "id": "bolum_1", "ad": "Yeşil Vadi", "biyom": "Orman",
        "ders": "Bilişim", "alt_konu": "Doğrusal Algoritma",
        "gorev": "Çocuğu labirent virajlarından geçirip eve ulaştırınız.",
        "kilitli": False, "yildiz": 0, "x": 80, "y": 280,
        "dogru_adimlar": [
            ("BAŞLA", "elips"), ("İLERİ YÜRÜ", "dikdortgen"), ("SAĞA DÖN", "dikdortgen"),
            ("İLERİ YÜRÜ", "dikdortgen"), ("SOLA DÖN", "dikdortgen"), ("İLERİ YÜRÜ", "dikdortgen"),
            ("KAPIYI ÇAL", "dikdortgen"), ("BİTİR", "elips"),
        ],
        "havuz": [
            ("BAŞLA", "elips", "elips"), ("İLERİ YÜRÜ", "dikdortgen", "dikdortgen"),
            ("SAĞA DÖN", "dikdortgen", "dikdortgen"), ("SOLA DÖN", "dikdortgen", "dikdortgen"),
            ("KAPIYI ÇAL", "dikdortgen", "dikdortgen"), ("BİTİR", "elips", "elips"),
            ("SAĞA DÖN", "eskenar_dortgen", "dikdortgen"), ("BİTİR", "dikdortgen", "elips"),
        ],
        "kosul_var_mi": False, "evet_yon": 1, "girdi_degeri": "",
        "nesne": "Karakter", "hedef": "Ev",
        "bilgi": "Algoritma, bir problemi çözmek için izlenen sıralı ve eksiksiz adımlardır. "
                 "Adımların sırası değişirse sonuç da değişir.",
        "mini_test": ("Aşağıdakilerden hangisi bir algoritmanın özelliğidir?",
                      ["Adımları sıralı ve anlaşılırdır", "Adımları rastgele sıralanır", "Sonu belirsizdir"],
                      "Algoritma sıralı, net ve sonlu adımlardan oluşur."),
    },
    {
        "id": "bolum_2", "ad": "Buzul Zirvesi", "biyom": "Buzul",
        "ders": "Fen Bilimleri", "alt_konu": "Sıcaklık ve Karar Dallanması",
        "gorev": "Sıcaklığı kontrol ederek (EVET/HAYIR) buhar bacasına giden yolu seçiniz.",
        "kilitli": True, "yildiz": 0, "x": 220, "y": 180,
        "dogru_adimlar": [
            ("BAŞLA", "elips"), ("ISI VER", "dikdortgen"), ("SICAKLIK >= 100°C Mİ?", "eskenar_dortgen"),
            ("EVET: SAĞA SAP", "dikdortgen"), ("İLERİ YÜRÜ", "dikdortgen"), ("BUHARLAŞTI (BİTİR)", "elips"),
        ],
        "havuz": [
            ("BAŞLA", "elips", "elips"), ("ISI VER", "dikdortgen", "dikdortgen"),
            ("SICAKLIK >= 100°C Mİ?", "eskenar_dortgen", "eskenar_dortgen"),
            ("EVET: SAĞA SAP", "dikdortgen", "dikdortgen"), ("HAYIR: DÜZ GİT", "dikdortgen", "dikdortgen"),
            ("İLERİ YÜRÜ", "dikdortgen", "dikdortgen"), ("BUHARLAŞTI (BİTİR)", "elips", "elips"),
            ("SICAKLIK >= 100°C Mİ?", "dikdortgen", "eskenar_dortgen"),
        ],
        "kosul_var_mi": True, "evet_yon": 1, "girdi_degeri": "🌡️ Sıcaklık: 105°C",
        "nesne": "Buz", "hedef": "Buhar Bacası",
        "bilgi": "Saf su, normal atmosfer basıncında 100°C'de kaynar ve buharlaşır. "
                 "Sıcaklık 100°C veya üstündeyse koşul EVET olur.",
        "mini_test": ("Normal atmosfer basıncında saf suyun kaynama noktası kaç °C'dir?",
                      ["100°C", "0°C", "50°C"],
                      "Saf su deniz seviyesinde 100°C'de kaynar."),
    },
    {
        "id": "bolum_3", "ad": "Okyanus Dibi", "biyom": "Okyanus",
        "ders": "Fen Bilimleri", "alt_konu": "Yoğunluk Karar Ağacı",
        "gorev": "Cismin yoğunluğunu okuyup suyla karşılaştırarak batan rotayı seçiniz.",
        "kilitli": True, "yildiz": 0, "x": 380, "y": 320,
        "dogru_adimlar": [
            ("BAŞLA", "elips"), ("YOĞUNLUĞU ÖLÇ", "paralelkenar"), ("YOĞUNLUK > 1 g/cm³ MÜ?", "eskenar_dortgen"),
            ("EVET: DİBE BAT", "dikdortgen"), ("İLERİ YÜRÜ", "dikdortgen"), ("SUDA BATTI (BİTİR)", "elips"),
        ],
        "havuz": [
            ("BAŞLA", "elips", "elips"), ("YOĞUNLUĞU ÖLÇ", "paralelkenar", "paralelkenar"),
            ("YOĞUNLUK > 1 g/cm³ MÜ?", "eskenar_dortgen", "eskenar_dortgen"),
            ("EVET: DİBE BAT", "dikdortgen", "dikdortgen"), ("HAYIR: YÜZEYDE KAL", "dikdortgen", "dikdortgen"),
            ("İLERİ YÜRÜ", "dikdortgen", "dikdortgen"), ("SUDA BATTI (BİTİR)", "elips", "elips"),
            ("YOĞUNLUĞU ÖLÇ", "dikdortgen", "paralelkenar"),
        ],
        "kosul_var_mi": True, "evet_yon": -1, "girdi_degeri": "⚖️ Yoğunluk: 2,7 g/cm³",
        "nesne": "Cisim", "hedef": "Okyanus Tabanı",
        "bilgi": "Suyun yoğunluğu yaklaşık 1 g/cm³'tür. Yoğunluğu sudan büyük olan cisimler batar, "
                 "küçük olanlar yüzer.",
        "mini_test": ("Yoğunluğu 2,7 g/cm³ olan bir cisim suya bırakılırsa ne olur?",
                      ["Batar", "Yüzer", "Havaya yükselir"],
                      "Cismin yoğunluğu suyunkinden (1 g/cm³) büyük olduğu için batar."),
    },
    {
        "id": "bolum_4", "ad": "Altın Çölü", "biyom": "Çöl",
        "ders": "Matematik", "alt_konu": "Çift Sayı ve Bölünebilme",
        "gorev": "Sayıyı okuyup 'Çift mi?' kararıyla sandık ayrımına ulaşınız.",
        "kilitli": True, "yildiz": 0, "x": 540, "y": 190,
        "dogru_adimlar": [
            ("BAŞLA", "elips"), ("SAYIYI OKU", "paralelkenar"), ("SAYI ÇİFT Mİ?", "eskenar_dortgen"),
            ("EVET: SAĞA DÖN", "dikdortgen"), ("İLERİ YÜRÜ", "dikdortgen"), ("ÇİFT SANDIĞI (BİTİR)", "elips"),
        ],
        "havuz": [
            ("BAŞLA", "elips", "elips"), ("SAYIYI OKU", "paralelkenar", "paralelkenar"),
            ("SAYI ÇİFT Mİ?", "eskenar_dortgen", "eskenar_dortgen"),
            ("EVET: SAĞA DÖN", "dikdortgen", "dikdortgen"), ("HAYIR: SOLA DÖN", "dikdortgen", "dikdortgen"),
            ("İLERİ YÜRÜ", "dikdortgen", "dikdortgen"), ("ÇİFT SANDIĞI (BİTİR)", "elips", "elips"),
            ("SAYI ÇİFT Mİ?", "paralelkenar", "eskenar_dortgen"),
        ],
        "kosul_var_mi": True, "evet_yon": 1, "girdi_degeri": "🔢 Sayı: 24",
        "nesne": "Sayı (24)", "hedef": "Çift Sandığı",
        "bilgi": "2'ye tam bölünen (bölümünden kalan 0 olan) sayılara çift sayı denir. "
                 "Çift sayıların birler basamağı 0, 2, 4, 6 veya 8'dir.",
        "mini_test": ("Bir sayının çift olması için 2'ye bölümünden kalan kaç olmalıdır?",
                      ["0", "1", "2"],
                      "Çift sayılar 2'ye tam bölünür, yani kalan 0'dır."),
    },
    {
        "id": "bolum_5", "ad": "Kozmik İstasyon", "biyom": "Uzay",
        "ders": "Matematik", "alt_konu": "Asal Sayı Kararı",
        "gorev": "Sayıyı okuyup asal mı diye sınayarak portal çıkışına ilerleyiniz.",
        "kilitli": True, "yildiz": 0, "x": 690, "y": 280,
        "dogru_adimlar": [
            ("BAŞLA", "elips"), ("SAYIYI OKU", "paralelkenar"), ("SAYI ASAL MI?", "eskenar_dortgen"),
            ("EVET: PORTALA GİT", "dikdortgen"), ("İLERİ YÜRÜ", "dikdortgen"), ("ASAL SANDIĞI (BİTİR)", "elips"),
        ],
        "havuz": [
            ("BAŞLA", "elips", "elips"), ("SAYIYI OKU", "paralelkenar", "paralelkenar"),
            ("SAYI ASAL MI?", "eskenar_dortgen", "eskenar_dortgen"),
            ("EVET: PORTALA GİT", "dikdortgen", "dikdortgen"), ("HAYIR: REDDET", "dikdortgen", "dikdortgen"),
            ("İLERİ YÜRÜ", "dikdortgen", "dikdortgen"), ("ASAL SANDIĞI (BİTİR)", "elips", "elips"),
            ("SAYI ASAL MI?", "dikdortgen", "eskenar_dortgen"),
        ],
        "kosul_var_mi": True, "evet_yon": -1, "girdi_degeri": "🔢 Sayı: 17",
        "nesne": "Sayı (17)", "hedef": "Kozmik Portal",
        "bilgi": "Asal sayı, yalnızca 1'e ve kendisine bölünebilen 1'den büyük doğal sayıdır. "
                 "Örneğin 2, 3, 5, 7, 11, 13, 17 asal sayılardır.",
        "mini_test": ("Aşağıdaki sayılardan hangisi asal sayıdır?",
                      ["17", "21", "27"],
                      "17 yalnızca 1 ve 17'ye bölünür. 21 = 3×7 ve 27 = 3×9 olduğu için asal değildir."),
    },
]

ROZETLER = {
    "ilk_adim": {"ad": "İlk Algoritmam", "aciklama": "1. Bölümü tamamla.", "kazanildi": False, "ikon": "🥉"},
    "hatasiz": {"ad": "Hatasız Programcı", "aciklama": "Hiç hata yapmadan bir bölüm bitir.", "kazanildi": False, "ikon": "⚡"},
    "karar_ustasi": {"ad": "Karar Mimarı", "aciklama": "EVET/HAYIR dallanmalı bir bölümü çöz.", "kazanildi": False, "ikon": "🔀"},
    "fen_kasifi": {"ad": "Fen Kâşifi", "aciklama": "Fen Bilimleri bölümlerini (2 ve 3) tamamla.", "kazanildi": False, "ikon": "🔬"},
    "mat_dehasi": {"ad": "Matematik Dehası", "aciklama": "Çift ve asal sayı bölümlerini (4 ve 5) bitir.", "kazanildi": False, "ikon": "📐"},
}

SAPKALAR = [("Kırmızı Şapka", "kirmizi", 0), ("Sihirbaz", "sihirbaz", 60), ("Uzay Kaskı", "kask", 120)]


class AlgoritmikDunyaOyunu:
    def __init__(self, root):
        self.root = root
        self.root.title("Algoritmik Dünya - TÜBİTAK 2209-A Eğitsel Oyun ve Araştırma Platformu")
        self.root.geometry("1340x900")
        self.root.configure(bg=THEME["bg_dark"])

        self.seviyeler = copy.deepcopy(SEVIYELER)
        self.rozetler = copy.deepcopy(ROZETLER)
        self.oyuncu = None  # giriş yapılana kadar None

        self.aktif_seviye_idx = 0
        self.ogrenci_adimlari = []
        self.animasyon_yuruyor = False
        self.can = BASLANGIC_CAN
        self.hata_sayisi = 0
        self.kalkan_aktif = False
        self.current_x, self.current_y = 135, 520
        self.pulse = 0
        self.aktif_ekran = "harita"
        self._gecis_aktif = False
        self.toast = None

        self._log_dosyasi_hazirla()
        self._kullanici_log_dosyasi_hazirla()

        self._ana_cerceveleri_kur()
        self._hud_guncelle()
        self._ekrani_ac_animasyonlu(self._giris_ekrani_icerik)
        self._genel_animasyon_dongusu()

    # =====================================================================
    # YARDIMCILAR
    # =====================================================================
    def _dugme(self, parent, text, bg, komut, fg="white", font=("Arial", 9, "bold"), padx=10, pady=5, **kw):
        b = tk.Label(parent, text=text, bg=bg, fg=fg, font=font, padx=padx, pady=pady, cursor=CURSOR, **kw)
        b.bind("<Button-1>", lambda e: komut())
        return b

    @staticmethod
    def _ad_temizle(ham):
        return re.sub(r"\s+", " ", ham).strip()

    @staticmethod
    def _ad_gecerli_mi(ad):
        """2-16 karakter; harf (Türkçe dahil), rakam, boşluk, - ve _ kabul edilir."""
        return re.fullmatch(r"[\w\- ]{2,16}", ad) is not None

    def _bugun(self):
        return datetime.now().strftime("%Y-%m-%d")

    # =====================================================================
    # VERİ: GÜNLÜK, İLERLEME, SKOR
    # =====================================================================
    def _log_dosyasi_hazirla(self):
        if not os.path.exists(LOG_DOSYASI):
            with open(LOG_DOSYASI, mode="w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow(
                    ["Zaman", "Kullanici", "Karakter", "Bolum", "Biyom", "Can", "Puan", "Durum", "Hata_Turu", "Sema"])

    def _log_yaz(self, durum, hata_turu="Yok"):
        sev = self.seviyeler[self.aktif_seviye_idx]
        sema = " -> ".join(f"[{m}:{t}]" for m, t in self.ogrenci_adimlari)
        try:
            with open(LOG_DOSYASI, mode="a", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow([
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"), self.oyuncu["isim"], self.oyuncu["tur"],
                    sev["ad"], sev["biyom"], self.can, self.oyuncu["puan"], durum, hata_turu, sema])
        except OSError:
            pass  # günlük yazılamazsa oyun durmasın

    def _oyuncu_varsayilan(self, ad):
        return {
            "isim": ad, "tur": "cocuk", "kiyafet": "#3b82f6",
            "sapka": "kirmizi", "sahip_sapkalar": ["kirmizi"],
            "puan": 150, "toplam_kazanilan": 0,
            "powerup_kalkan": 1, "powerup_ipucu": 2, "gunluk_gorev": "",
        }

    def _veri_oku(self):
        """ilerleme.json -> {"kullanicilar": {ad: kayit}}. Eski (v2) biçimini de okur."""
        try:
            with open(ILERLEME_DOSYASI, encoding="utf-8") as f:
                ham = json.load(f)
        except (OSError, ValueError):
            return {"kullanicilar": {}}
        if not isinstance(ham, dict):
            return {"kullanicilar": {}}
        if isinstance(ham.get("kullanicilar"), dict):
            return {"kullanicilar": ham["kullanicilar"]}
        # v2 biçimi: üst düzeyde ad/kod -> kayıt
        return {"kullanicilar": {k: v for k, v in ham.items()
                                 if not k.startswith("_") and isinstance(v, dict)}}

    def _veri_yaz(self, veri):
        try:
            with open(ILERLEME_DOSYASI, "w", encoding="utf-8") as f:
                json.dump(veri, f, ensure_ascii=False, indent=2)
        except OSError:
            pass

    def _kullanicilar(self):
        return self._veri_oku()["kullanicilar"]

    def _ilerleme_kaydet(self):
        if not self.oyuncu:
            return
        veri = self._veri_oku()
        o = self.oyuncu
        veri["kullanicilar"][o["isim"]] = {
            "tur": o["tur"], "kiyafet": o["kiyafet"], "sapka": o["sapka"],
            "sahip_sapkalar": o["sahip_sapkalar"], "puan": o["puan"],
            "toplam_kazanilan": o["toplam_kazanilan"],
            "powerup_kalkan": o["powerup_kalkan"], "powerup_ipucu": o["powerup_ipucu"],
            "gunluk_gorev": o["gunluk_gorev"],
            "yildizlar": {s["id"]: s["yildiz"] for s in self.seviyeler},
            "rozetler": [rid for rid, r in self.rozetler.items() if r["kazanildi"]],
        }
        self._veri_yaz(veri)

    def _ilerleme_yukle(self, ad):
        """Kullanıcının kayıtlı verisini yükler. Kayıt yoksa varsayılanlarla başlar."""
        self.oyuncu = self._oyuncu_varsayilan(ad)
        kayit = self._kullanicilar().get(ad, {})
        if isinstance(kayit, dict):
            for k in ("tur", "kiyafet", "sapka", "puan", "powerup_kalkan", "powerup_ipucu", "gunluk_gorev"):
                if k in kayit:
                    self.oyuncu[k] = kayit[k]
            self.oyuncu["sahip_sapkalar"] = list(kayit.get("sahip_sapkalar", ["kirmizi"]))
            try:
                toplam = int(kayit.get("toplam_kazanilan", max(0, int(kayit.get("puan", 150)) - 150)))
            except (TypeError, ValueError):
                toplam = 0
            self.oyuncu["toplam_kazanilan"] = max(0, toplam)
            yild = kayit.get("yildizlar", {})
            kaz = set(kayit.get("rozetler", []))
        else:
            yild, kaz = {}, set()
        for s in self.seviyeler:
            try:
                s["yildiz"] = int(yild.get(s["id"], 0))
            except (TypeError, ValueError, AttributeError):
                s["yildiz"] = 0
        for rid, r in self.rozetler.items():
            r["kazanildi"] = rid in kaz
        self._kilitleri_hesapla()

    def _kilitleri_hesapla(self):
        for i, s in enumerate(self.seviyeler):
            s["kilitli"] = i > 0 and self.seviyeler[i - 1]["yildiz"] == 0

    def _puan_kazan(self, miktar):
        """Kazanılan TP hem harcanabilir puana hem skor tablosundaki toplama eklenir."""
        self.oyuncu["puan"] += miktar
        self.oyuncu["toplam_kazanilan"] += miktar

    # ---- Kullanıcı olay günlüğü (kayıt / giriş / çıkış) ----
    def _kullanici_log_dosyasi_hazirla(self):
        if not os.path.exists(KULLANICI_LOG_DOSYASI):
            try:
                with open(KULLANICI_LOG_DOSYASI, "w", newline="", encoding="utf-8") as f:
                    csv.writer(f).writerow(["Zaman", "Kullanici", "Olay"])
            except OSError:
                pass

    def _kullanici_log_yaz(self, ad, olay):
        try:
            with open(KULLANICI_LOG_DOSYASI, "a", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"), ad, olay])
        except OSError:
            pass

    # =====================================================================
    # EKRAN GEÇİŞİ
    # =====================================================================
    def _ekrani_ac_animasyonlu(self, ekran_fonksiyonu):
        if self._gecis_aktif:
            return
        self._gecis_aktif = True
        for widget in self.ana_icerik.winfo_children():
            widget.destroy()
        ekran_fonksiyonu()
        children = self.ana_icerik.winfo_children()
        for widget in children:
            widget.pack_configure(pady=(20, 0))

        def animasyon(adim=0):
            if adim >= 10:
                for widget in children:
                    if widget.winfo_exists():
                        widget.pack_configure(pady=0)
                self._gecis_aktif = False
                return
            for widget in children:
                if widget.winfo_exists():
                    widget.pack_configure(pady=(20 - adim * 2, 0))
            self.root.after(20, lambda: animasyon(adim + 1))

        animasyon(0)

    def _git(self, ekran_fonksiyonu):
        """Oyun animasyonu sürerken veya giriş yapılmadan ekran değiştirmeyi engeller."""
        if self.animasyon_yuruyor or self.oyuncu is None:
            return
        self._ekrani_ac_animasyonlu(ekran_fonksiyonu)

    # =====================================================================
    # ANA ÇERÇEVE VE HUD
    # =====================================================================
    def _ana_cerceveleri_kur(self):
        self.hud_frame = tk.Frame(self.root, bg="#1e1b4b", padx=16, pady=10)
        self.hud_frame.pack(fill=tk.X)

        nav_sol = tk.Frame(self.hud_frame, bg="#1e1b4b")
        nav_sol.pack(side=tk.LEFT)
        for metin, komut, bg, fg in [
            ("🗺️ Harita", lambda: self._git(self._harita_ekrani_icerik), "#312e81", "white"),
            ("👤 Gardırop", lambda: self._git(self._gardirob_ekrani_icerik), "#312e81", "white"),
            ("🏆 Başarımlar", self._rozetler_modalini_ac, "#312e81", "white"),
            ("🥇 Skorlar", lambda: self._git(self._liderlik_ekrani_icerik), "#312e81", "white"),
            ("📊 Öğretmen Paneli", lambda: self._git(self._ogretmen_paneli_icerik), "#4338ca", "#facc15"),
            ("🔁 Kullanıcı Değiştir", self._kullanici_degistir, "#7f1d1d", "white"),
        ]:
            self._dugme(nav_sol, metin, bg, komut, fg=fg, font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=3)

        nav_sag = tk.Frame(self.hud_frame, bg="#1e1b4b")
        nav_sag.pack(side=tk.RIGHT)
        self.lbl_hud_isim = tk.Label(nav_sag, fg="white", bg="#1e1b4b", font=("Arial", 10, "bold"))
        self.lbl_hud_isim.pack(side=tk.LEFT, padx=8)
        self.lbl_hud_puan = tk.Label(nav_sag, fg=THEME["gold"], bg="#1e1b4b", font=("Arial", 10, "bold"))
        self.lbl_hud_puan.pack(side=tk.LEFT, padx=8)
        self.lbl_hud_can = tk.Label(nav_sag, fg=THEME["heart"], bg="#1e1b4b", font=("Arial", 12))
        self.lbl_hud_can.pack(side=tk.LEFT, padx=8)

        self.ana_icerik = tk.Frame(self.root, bg=THEME["bg_dark"])
        self.ana_icerik.pack(fill=tk.BOTH, expand=True)

    def _hud_guncelle(self):
        o = self.oyuncu
        if o is None:
            self.lbl_hud_isim.config(text="👤 Giriş yapılmadı")
            self.lbl_hud_puan.config(text="")
            self.lbl_hud_can.config(text="")
            return
        self.lbl_hud_isim.config(text=f"👤 {o['isim']}")
        self.lbl_hud_puan.config(text=f"⭐ {o['puan']} TP")
        kalkan = " 🛡️" if self.kalkan_aktif else ""
        self.lbl_hud_can.config(text="❤️" * max(0, self.can) + kalkan)

    # =====================================================================
    # KULLANICI GİRİŞİ
    # =====================================================================
    def _giris_ekrani_icerik(self):
        self.aktif_ekran = "giris"
        frame = tk.Frame(self.ana_icerik, bg="#0f172a", padx=40, pady=30)
        frame.pack(fill=tk.BOTH, expand=True)
        kullanicilar = self._kullanicilar()
        ilk_kez = not kullanicilar

        tk.Label(frame, text="🎮 ALGORİTMİK DÜNYA'YA HOŞ GELDİN!", fg="#facc15", bg="#0f172a",
                 font=("Arial", 18, "bold")).pack(anchor="w", pady=(0, 6))
        if ilk_kez:
            tk.Label(frame, text="Uygulama ilk kez başlatılıyor. Başlamak için bir kullanıcı adı belirle.",
                     fg="#94a3b8", bg="#0f172a", font=("Arial", 11)).pack(anchor="w", pady=(0, 18))
        else:
            tk.Label(frame, text="Oynayacak kullanıcıyı seç ya da yeni bir kullanıcı ekle.",
                     fg="#94a3b8", bg="#0f172a", font=("Arial", 11)).pack(anchor="w", pady=(0, 14))
            tk.Label(frame, text="Kayıtlı kullanıcılar", fg="#38bdf8", bg="#0f172a",
                     font=("Arial", 11, "bold")).pack(anchor="w")
            kutu = tk.Frame(frame, bg="#0f172a")
            kutu.pack(anchor="w", pady=(4, 8))
            sb = tk.Scrollbar(kutu)
            self.lst_kullanicilar = tk.Listbox(kutu, height=8, width=44, font=("Arial", 11), activestyle="none",
                                               exportselection=False, yscrollcommand=sb.set)
            sb.config(command=self.lst_kullanicilar.yview)
            self._giris_adlari = sorted(kullanicilar, key=str.casefold)
            for ad in self._giris_adlari:
                k = kullanicilar[ad] if isinstance(kullanicilar[ad], dict) else {}
                self.lst_kullanicilar.insert(tk.END, f"{ad}   ({k.get('puan', 0)} TP)")
            self.lst_kullanicilar.pack(side=tk.LEFT)
            sb.pack(side=tk.LEFT, fill=tk.Y)
            self.lst_kullanicilar.bind("<Double-Button-1>", lambda e: self._listeden_giris())
            self._dugme(frame, "▶ Seçili Kullanıcıyla Gir", "#10b981", self._listeden_giris,
                        font=("Arial", 10, "bold"), padx=16, pady=8).pack(anchor="w", pady=(0, 18))
            tk.Label(frame, text="Yeni kullanıcı", fg="#38bdf8", bg="#0f172a",
                     font=("Arial", 11, "bold")).pack(anchor="w")

        satir = tk.Frame(frame, bg="#0f172a")
        satir.pack(anchor="w", pady=6)
        self.ent_yeni_kullanici = tk.Entry(satir, font=("Arial", 12), width=22)
        self.ent_yeni_kullanici.pack(side=tk.LEFT, padx=(0, 8))
        self.ent_yeni_kullanici.bind("<Return>", lambda e: self._yeni_kullanici_ekle())
        self.ent_yeni_kullanici.focus_set()
        self._dugme(satir, "➕ Ekle ve Başla", THEME["primary"], self._yeni_kullanici_ekle,
                    font=("Arial", 10, "bold"), padx=14, pady=6).pack(side=tk.LEFT)
        tk.Label(frame, text="2-16 karakter. Gerçek adın yerine takma ad kullanabilirsin.\n"
                             "Kullanıcı adları kayıt dosyalarında tutulur.",
                 fg="#64748b", bg="#0f172a", font=("Arial", 9), justify=tk.LEFT).pack(anchor="w", pady=(4, 0))

    def _listeden_giris(self):
        sec = self.lst_kullanicilar.curselection()
        if not sec:
            self._notify("Kullanıcı Seç", "Önce listeden bir kullanıcı seç.", "warning")
            return
        self._giris_yap(self._giris_adlari[sec[0]])

    def _yeni_kullanici_ekle(self):
        ad = self._ad_temizle(self.ent_yeni_kullanici.get())
        if not self._ad_gecerli_mi(ad):
            self._notify("Geçersiz Ad", "Kullanıcı adı 2-16 karakter olmalı; harf, rakam, boşluk, - ve _ kullanılabilir.", "warning")
            return
        if ad.casefold() in {k.casefold() for k in self._kullanicilar()}:
            self._notify("Ad Kullanımda", "Bu kullanıcı adı zaten var. Listeden seçebilir ya da başka bir ad yazabilirsin.", "warning")
            return
        self._giris_yap(ad, yeni=True)

    def _giris_yap(self, ad, yeni=False):
        if self._gecis_aktif or self.animasyon_yuruyor:
            return
        self._ilerleme_yukle(ad)
        self.aktif_seviye_idx = 0
        self.ogrenci_adimlari = []
        self.can = BASLANGIC_CAN
        self.hata_sayisi = 0
        self.kalkan_aktif = False
        self._ilerleme_kaydet()
        self._kullanici_log_yaz(ad, "Kayit" if yeni else "Giris")
        self._hud_guncelle()
        self._ekrani_ac_animasyonlu(self._harita_ekrani_icerik)

    def _kullanici_degistir(self):
        if self.oyuncu is None or self._gecis_aktif or self.animasyon_yuruyor:
            return
        self._ilerleme_kaydet()
        self._kullanici_log_yaz(self.oyuncu["isim"], "Cikis")
        self.oyuncu = None
        self.ogrenci_adimlari = []
        self.can = BASLANGIC_CAN
        self.hata_sayisi = 0
        self.kalkan_aktif = False
        self._hud_guncelle()
        self._ekrani_ac_animasyonlu(self._giris_ekrani_icerik)

    # =====================================================================
    # HARİTA
    # =====================================================================
    def _harita_ekrani_icerik(self):
        self.aktif_ekran = "harita"
        frame = tk.Frame(self.ana_icerik, bg="#0f172a", padx=20, pady=20)
        frame.pack(fill=tk.BOTH, expand=True)

        header = tk.Frame(frame, bg="#0f172a")
        header.pack(fill=tk.X, pady=(0, 10))
        tk.Label(header, text="🗺️ ALGORİTMA DÜNYA HARİTASI", fg="#facc15", bg="#0f172a", font=("Arial", 16, "bold")).pack(side=tk.LEFT)
        tk.Label(header, text="Bir adaya tıklayarak maceraya başla!", fg="#94a3b8", bg="#0f172a", font=("Arial", 10)).pack(side=tk.LEFT, padx=14, pady=3)

        bitti = self.oyuncu["gunluk_gorev"] == self._bugun()
        gorev_metni = ("✅ GÜNLÜK GÖREV TAMAMLANDI! Yarın yeni görev seni bekliyor."
                       if bitti else "🎯 GÜNLÜK GÖREV: Bir bölümü HİÇ HATA yapmadan bitir! (+30 TP)")
        gorev_bar = tk.Frame(frame, bg="#1e1b4b", padx=14, pady=8, highlightbackground="#4f46e5", highlightthickness=1)
        gorev_bar.pack(fill=tk.X, pady=(0, 14))
        tk.Label(gorev_bar, text=gorev_metni, fg="#38bdf8", bg="#1e1b4b", font=("Arial", 9, "bold")).pack(side=tk.LEFT)

        self.canvas_harita = tk.Canvas(frame, bg="#0284c7", highlightthickness=0)
        self.canvas_harita.pack(fill=tk.BOTH, expand=True)
        self._harita_adalarini_ciz()

    def _harita_adalarini_ciz(self):
        if self.aktif_ekran != "harita" or not hasattr(self, "canvas_harita") or not self.canvas_harita.winfo_exists():
            return
        c = self.canvas_harita
        c.delete("all")
        for wy in range(40, 600, 60):
            c.create_line(0, wy, 1340, wy, fill="#0369a1", width=2, dash=(20, 30))
        for i in range(len(self.seviyeler) - 1):
            s1, s2 = self.seviyeler[i], self.seviyeler[i + 1]
            c.create_line(s1["x"] + 50, s1["y"] + 40, s2["x"] + 50, s2["y"] + 40, fill="#fde047", width=4, dash=(6, 6))

        ikonlar = {"Orman": "🌲", "Buzul": "❄️", "Okyanus": "🌊", "Çöl": "🏜️", "Uzay": "🚀"}
        for idx, sev in enumerate(self.seviyeler):
            x, y = sev["x"], sev["y"]
            kilitli = sev["kilitli"]
            tag = f"ada_{idx}"
            tags = () if kilitli else (tag,)

            c.create_oval(x - 10, y + 10, x + 110, y + 80, fill="#075985", outline="")
            c.create_oval(x, y, x + 100, y + 70, fill="#64748b" if kilitli else "#22c55e",
                          outline="#ffffff", width=2.5, tags=tags)
            c.create_text(x + 50, y + 25, text=ikonlar.get(sev["biyom"], "🚩"), font=("Arial", 16), tags=tags)
            if kilitli:
                c.create_text(x + 50, y + 48, text="🔒 Kilitli", font=("Arial", 8, "bold"), fill="#f8fafc")
            else:
                yildiz = "⭐" * sev["yildiz"] if sev["yildiz"] > 0 else "YENİ!"
                c.create_text(x + 50, y + 48, text=yildiz, font=("Arial", 8, "bold"), fill=THEME["gold"], tags=tags)
                if sev["yildiz"] == 0 and (idx == 0 or self.seviyeler[idx - 1]["yildiz"] > 0):
                    p = math.sin(self.pulse) * 6
                    c.create_oval(x - p, y - p, x + 100 + p, y + 70 + p, outline="#facc15", width=2)
            c.create_text(x + 50, y + 86, text=sev["ad"], font=("Arial", 9, "bold"), fill="#ffffff", tags=tags)
            c.create_text(x + 50, y + 102, text=sev["ders"], font=("Arial", 8), fill="#e0f2fe")
            if not kilitli:
                c.tag_bind(tag, "<Button-1>", lambda e, i=idx: self._bolum_baslat(i))

    # =====================================================================
    # GARDIROP
    # =====================================================================
    def _gardirob_ekrani_icerik(self):
        self.aktif_ekran = "gardirob"
        frame = tk.Frame(self.ana_icerik, bg="#0f172a", padx=30, pady=20)
        frame.pack(fill=tk.BOTH, expand=True)
        tk.Label(frame, text="👤 KARAKTER GELİŞTİRME ODASI", fg="#38bdf8", bg="#0f172a", font=("Arial", 16, "bold")).pack(anchor="w", pady=(0, 10))

        govde = tk.Frame(frame, bg="#0f172a")
        govde.pack(fill=tk.BOTH, expand=True)

        sol = tk.Frame(govde, bg="#1e293b", padx=20, pady=20, highlightbackground="#38bdf8", highlightthickness=1)
        sol.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 14))
        tk.Label(sol, text="Canlı Önizleme", fg="#94a3b8", bg="#1e293b", font=("Arial", 11, "bold")).pack()
        self.canvas_avatar = tk.Canvas(sol, bg="#0f172a", width=220, height=260, highlightthickness=0)
        self.canvas_avatar.pack(pady=10)

        tk.Label(sol, text=f"👤 {self.oyuncu['isim']}", fg="white", bg="#1e293b",
                 font=("Arial", 13, "bold")).pack(pady=(4, 2))
        tk.Label(sol, text=f"⭐ {self.oyuncu['puan']} TP (harcanabilir)\n🏆 {self.oyuncu['toplam_kazanilan']} TP toplam kazanılan",
                 fg="#facc15", bg="#1e293b", font=("Arial", 9, "bold"), justify=tk.CENTER).pack()
        tk.Label(sol, text="Kıyafet ve şapkalar bu kullanıcıya özeldir.",
                 fg="#94a3b8", bg="#1e293b", font=("Arial", 8)).pack(pady=(8, 0))

        sag = tk.Frame(govde, bg="#1e293b", padx=20, pady=16)
        sag.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        tk.Label(sag, text="1. Karakter Türü", fg="#facc15", bg="#1e293b", font=("Arial", 11, "bold")).pack(anchor="w")
        tur = tk.Frame(sag, bg="#1e293b")
        tur.pack(anchor="w", pady=6)
        self._dugme(tur, "👦 İnsan (Çocuk)", "#3b82f6", lambda: self._karakter_turu_ayarla("cocuk"), padx=12, pady=6).pack(side=tk.LEFT, padx=4)
        self._dugme(tur, "🤖 Sibernetik Robot", "#8b5cf6", lambda: self._karakter_turu_ayarla("robot"), padx=12, pady=6).pack(side=tk.LEFT, padx=4)

        tk.Label(sag, text="2. Şapka ve Aksesuar Mağazası", fg="#facc15", bg="#1e293b", font=("Arial", 11, "bold")).pack(anchor="w", pady=(14, 4))
        sapka = tk.Frame(sag, bg="#1e293b")
        sapka.pack(anchor="w", pady=4)
        for ad, kod, fiyat in SAPKALAR:
            durum = "Sende" if kod in self.oyuncu["sahip_sapkalar"] else f"{fiyat} TP"
            self._dugme(sapka, f"{ad}\n({durum})", "#334155", lambda k=kod, f=fiyat: self._sapka_satin_al(k, f),
                        font=("Arial", 8, "bold"), padx=8, pady=6, relief=tk.RAISED).pack(side=tk.LEFT, padx=4)

        tk.Label(sag, text="3. Kostüm Rengi", fg="#facc15", bg="#1e293b", font=("Arial", 11, "bold")).pack(anchor="w", pady=(14, 4))
        renk = tk.Frame(sag, bg="#1e293b")
        renk.pack(anchor="w", pady=4)
        for ad, hx in [("Mavi", "#3b82f6"), ("Zümrüt", "#10b981"), ("Mor", "#8b5cf6"), ("Turuncu", "#f97316")]:
            self._dugme(renk, ad, hx, lambda r=hx: self._kiyafet_ayarla(r), font=("Arial", 8, "bold"), padx=10, pady=5).pack(side=tk.LEFT, padx=4)

        tk.Label(sag, text=f"💡 İpucu: {self.oyuncu['powerup_ipucu']}   🛡️ Kalkan: {self.oyuncu['powerup_kalkan']}",
                 fg="#e2e8f0", bg="#1e293b", font=("Arial", 10, "bold")).pack(anchor="w", pady=(18, 0))
        tk.Label(sag, text="Her bölümü ilk kez bitirince +1 ipucu, 3 yıldızla bitirince +1 kalkan kazanırsın.",
                 fg="#94a3b8", bg="#1e293b", font=("Arial", 8)).pack(anchor="w")

        self._avatar_onizleme_ciz()

    def _avatar_onizleme_ciz(self):
        if hasattr(self, "canvas_avatar") and self.canvas_avatar.winfo_exists():
            self.canvas_avatar.delete("all")
            self._ciz_karakter(self.canvas_avatar, 110, 130)

    def _karakter_turu_ayarla(self, tur):
        self.oyuncu["tur"] = tur
        self._ilerleme_kaydet()
        self._avatar_onizleme_ciz()

    def _sapka_satin_al(self, kod, fiyat):
        o = self.oyuncu
        if o["sapka"] == kod:
            self._notify("Bilgi", "Bu aksesuar zaten takılı.", "info")
        elif kod in o["sahip_sapkalar"]:
            o["sapka"] = kod
            self._avatar_onizleme_ciz()
            self._ilerleme_kaydet()
        elif o["puan"] >= fiyat:
            o["puan"] -= fiyat
            o["sapka"] = kod
            o["sahip_sapkalar"].append(kod)
            self._hud_guncelle()
            self._avatar_onizleme_ciz()
            self._ilerleme_kaydet()
            self._notify("Giyildi! 🎩", "Yeni aksesuar kuşanıldı!", "success")
            self._ekrani_ac_animasyonlu(self._gardirob_ekrani_icerik)
        else:
            self._notify("Yetersiz Puan", f"Bu eşya için {fiyat} TP gerekiyor.", "warning")

    def _kiyafet_ayarla(self, renk):
        self.oyuncu["kiyafet"] = renk
        self._ilerleme_kaydet()
        self._avatar_onizleme_ciz()

    # =====================================================================
    # ROZETLER
    # =====================================================================
    def _rozetler_modalini_ac(self):
        if self.oyuncu is None:
            return
        overlay = tk.Frame(self.root, bg="#000000")
        overlay.place(x=0, y=0, relwidth=1, relheight=1)
        card = tk.Frame(overlay, bg="#1e293b", padx=24, pady=20, highlightthickness=2, highlightbackground="#facc15")
        card.place(relx=0.5, rely=0.5, anchor="center", width=540, height=440)
        tk.Label(card, text="🏆 KAZANILAN BAŞARIMLAR VE ROZETLER", fg="#facc15", bg="#1e293b", font=("Arial", 13, "bold")).pack(pady=(0, 10))

        for r in self.rozetler.values():
            row = tk.Frame(card, bg="#0f172a", padx=10, pady=8, highlightbackground="#334155", highlightthickness=1)
            row.pack(fill=tk.X, pady=3)
            tk.Label(row, text=r["ikon"] if r["kazanildi"] else "🔒", font=("Arial", 16), bg="#0f172a").pack(side=tk.LEFT, padx=8)
            txt = tk.Frame(row, bg="#0f172a")
            txt.pack(side=tk.LEFT)
            tk.Label(txt, text=r["ad"], fg="#ffffff" if r["kazanildi"] else "#64748b", bg="#0f172a", font=("Arial", 10, "bold")).pack(anchor="w")
            tk.Label(txt, text=r["aciklama"], fg="#94a3b8", bg="#0f172a", font=("Arial", 8)).pack(anchor="w")
            tk.Label(row, text="KAZANILDI" if r["kazanildi"] else "KİLİTLİ",
                     fg="#10b981" if r["kazanildi"] else "#ef4444", bg="#0f172a", font=("Arial", 8, "bold")).pack(side=tk.RIGHT, padx=8)

        self._dugme(card, "Kapat", "#ef4444", overlay.destroy, padx=16, pady=6).pack(pady=12)

    # =====================================================================
    # ÖĞRETMEN PANELİ
    # =====================================================================
    def _ogretmen_paneli_icerik(self):
        self.aktif_ekran = "ogretmen"
        frame = tk.Frame(self.ana_icerik, bg="#0f172a", padx=24, pady=16)
        frame.pack(fill=tk.BOTH, expand=True)

        header = tk.Frame(frame, bg="#0f172a")
        header.pack(fill=tk.X, pady=(0, 12))
        tk.Label(header, text="📊 ÖĞRETMEN & ARAŞTIRMACI ANALİTİK PANELİ", fg="#38bdf8", bg="#0f172a", font=("Arial", 15, "bold")).pack(side=tk.LEFT)
        tk.Label(header, text="(Tüm kullanıcıların birleşik verisi)", fg="#94a3b8", bg="#0f172a", font=("Arial", 9)).pack(side=tk.LEFT, padx=12, pady=3)

        basarili = hata = telafi_d = telafi_y = ipucu = 0
        hata_turleri = {}
        try:
            with open(LOG_DOSYASI, encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    d = row.get("Durum")
                    if d == "Başarılı":
                        basarili += 1
                    elif d == "Hata":
                        hata += 1
                        ht = row.get("Hata_Turu", "Yok")
                        if ht != "Yok":
                            hata_turleri[ht] = hata_turleri.get(ht, 0) + 1
                    elif d == "Telafi_Dogru":
                        telafi_d += 1
                    elif d == "Telafi_Yanlis":
                        telafi_y += 1
                    elif d == "Ipucu":
                        ipucu += 1
        except OSError:
            pass

        deneme = basarili + hata
        oran = int(basarili / deneme * 100) if deneme else 0
        telafi_top = telafi_d + telafi_y
        telafi_oran = f"%{int(telafi_d / telafi_top * 100)}" if telafi_top else "-"
        en_sik = HATA_ADLARI.get(max(hata_turleri, key=hata_turleri.get), "-") if hata_turleri else "Tespit Yok"

        kart_bar = tk.Frame(frame, bg="#0f172a")
        kart_bar.pack(fill=tk.X, pady=(0, 16))
        for baslik, deger, renk in [
            ("Toplam Deneme", str(deneme), "#38bdf8"),
            ("Başarı Oranı", f"%{oran}", "#10b981"),
            ("Tamamlanan Bölüm", f"{sum(1 for s in self.seviyeler if s['yildiz'] > 0)}/{len(self.seviyeler)}", "#facc15"),
            ("En Sık Hata", en_sik, "#f43f5e"),
            ("Telafi Başarısı", telafi_oran, "#a78bfa"),
            ("İpucu Kullanımı", str(ipucu), "#fb923c"),
        ]:
            c = tk.Frame(kart_bar, bg="#1e293b", padx=14, pady=12, highlightbackground=renk, highlightthickness=1)
            c.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=4)
            tk.Label(c, text=baslik, fg="#94a3b8", bg="#1e293b", font=("Arial", 8, "bold")).pack(anchor="w")
            tk.Label(c, text=deger, fg=renk, bg="#1e293b", font=("Arial", 13, "bold")).pack(anchor="w", pady=(4, 0))

        gf = tk.Frame(frame, bg="#1e293b", padx=16, pady=14, highlightbackground="#334155", highlightthickness=1)
        gf.pack(fill=tk.BOTH, expand=True)
        tk.Label(gf, text="Akış Şeması Kavram Yanılgısı Dağılımı", fg="white", bg="#1e293b", font=("Arial", 11, "bold")).pack(anchor="w", pady=(0, 10))
        cg = tk.Canvas(gf, bg="#0f172a", height=260, highlightthickness=0)
        cg.pack(fill=tk.BOTH, expand=True)

        if hata_turleri:
            max_v = max(hata_turleri.values())
            gy = 20
            for kod, adet in sorted(hata_turleri.items(), key=lambda x: -x[1]):
                w_px = int(adet / max_v * 450)
                cg.create_text(190, gy + 10, text=f"{HATA_ADLARI.get(kod, kod)} ({adet})", fill="#e2e8f0", font=("Arial", 9, "bold"), anchor="e")
                cg.create_rectangle(200, gy, 200 + w_px, gy + 18, fill="#ef4444", outline="")
                gy += 32
        else:
            cg.create_text(300, 80, text="Henüz kaydedilmiş kavram hatası verisi bulunmuyor.", fill="#64748b", font=("Arial", 10))

    # =====================================================================
    # SKOR TABLOSU (GERÇEK VERİ)
    # =====================================================================
    def _liderlik_ekrani_icerik(self):
        self.aktif_ekran = "liderlik"
        self._ilerleme_kaydet()  # güncel puanın dosyada olması için
        frame = tk.Frame(self.ana_icerik, bg="#0f172a", padx=40, pady=24)
        frame.pack(fill=tk.BOTH, expand=True)
        tk.Label(frame, text="🥇 SKOR TABLOSU", fg=THEME["gold"], bg="#0f172a", font=("Arial", 16, "bold")).pack(anchor="w", pady=(0, 4))
        tk.Label(frame, text="Bu bilgisayardaki tüm kullanıcılar, kazandıkları toplam TP'ye göre sıralanır. "
                             "Mağazada harcanan TP sıralamayı düşürmez.",
                 fg="#94a3b8", bg="#0f172a", font=("Arial", 9)).pack(anchor="w", pady=(0, 12))

        satirlar = []
        for ad, k in self._kullanicilar().items():
            if not isinstance(k, dict):
                continue
            try:
                mevcut = int(k.get("puan", 0))
                toplam = int(k.get("toplam_kazanilan", max(0, mevcut - 150)))
            except (TypeError, ValueError):
                continue
            try:
                tamam = sum(1 for v in (k.get("yildizlar") or {}).values() if int(v) > 0)
            except (TypeError, ValueError, AttributeError):
                tamam = 0
            rozet = len(k["rozetler"]) if isinstance(k.get("rozetler"), list) else 0
            satirlar.append({"ad": ad, "mevcut": mevcut, "toplam": toplam, "tamam": tamam, "rozet": rozet})
        satirlar.sort(key=lambda d: (-d["toplam"], -d["tamam"], d["ad"].casefold()))

        sutunlar = [5, 22, 11, 8, 12, 14]

        def satir_ciz(degerler, bg, renkler, fontlar):
            satir = tk.Frame(frame, bg=bg, padx=16, pady=8, highlightbackground="#4f46e5", highlightthickness=1)
            satir.pack(fill=tk.X, pady=3)
            for metin, w, renk, fnt in zip(degerler, sutunlar, renkler, fontlar):
                tk.Label(satir, text=metin, width=w, anchor="w", fg=renk, bg=bg, font=fnt).pack(side=tk.LEFT)

        satir_ciz(["Sıra", "Kullanıcı", "Bölüm", "Rozet", "Mevcut TP", "Toplam TP"], "#0f172a",
                  ["#64748b"] * 6, [("Arial", 9, "bold")] * 6)

        def kullanici_satiri(sira, d):
            ben = d["ad"] == self.oyuncu["isim"]
            bg = "#312e81" if ben else "#1e293b"
            sira_metni = {1: "🥇", 2: "🥈", 3: "🥉"}.get(sira, f"#{sira}")
            satir_ciz(
                [sira_metni, d["ad"] + ("  (sen)" if ben else ""), f"{d['tamam']}/{len(self.seviyeler)} bölüm",
                 f"🏆 {d['rozet']}/{len(self.rozetler)}", f"{d['mevcut']} TP", f"{d['toplam']} TP"],
                bg, [THEME["gold"], "white", "#38bdf8", "#fbbf24", "#94a3b8", THEME["gold"]],
                [("Arial", 12, "bold"), ("Arial", 11, "bold"), ("Arial", 9), ("Arial", 9), ("Arial", 9), ("Arial", 11, "bold")])

        ilk_on = satirlar[:10]
        for i, d in enumerate(ilk_on, start=1):
            kullanici_satiri(i, d)
        if not any(d["ad"] == self.oyuncu["isim"] for d in ilk_on):
            for i, d in enumerate(satirlar, start=1):
                if d["ad"] == self.oyuncu["isim"]:
                    tk.Label(frame, text="⋮", fg="#64748b", bg="#0f172a", font=("Arial", 12)).pack()
                    kullanici_satiri(i, d)
                    break

    # =====================================================================
    # OYUN EKRANI
    # =====================================================================
    def _bolum_baslat(self, idx):
        if self.animasyon_yuruyor or self.seviyeler[idx]["kilitli"]:
            return
        self.aktif_seviye_idx = idx
        self.can = BASLANGIC_CAN
        self.hata_sayisi = 0
        self.kalkan_aktif = False
        self._hud_guncelle()
        self._ekrani_ac_animasyonlu(self._oyun_ekrani_icerik)

    def _oyun_ekrani_icerik(self):
        self.aktif_ekran = "oyun"
        sev = self.seviyeler[self.aktif_seviye_idx]
        biyom = BIYOM_TEMALARI[sev["biyom"]]

        govde = tk.Frame(self.ana_icerik, bg=THEME["bg_dark"], padx=12, pady=8)
        govde.pack(fill=tk.BOTH, expand=True)

        sol = tk.Frame(govde, bg="#ffffff", padx=10, pady=10)
        sol.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 6))
        tk.Label(sol, text=f"🎨 {sev['ad']} Havuzu", fg="#0f172a", bg="#ffffff", font=("Arial", 10, "bold")).pack(anchor="w")
        self.palet_frame = tk.Frame(sol, bg="#ffffff", width=220)
        self.palet_frame.pack(fill=tk.BOTH, expand=True, pady=4)

        orta = tk.Frame(govde, bg="#ffffff", padx=12, pady=10)
        orta.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=4)
        tk.Label(orta, text=f"🧩 Akış Şeması: {sev['alt_konu']}  ({sev['ders']})", fg="#0f172a", bg="#ffffff", font=("Arial", 10, "bold")).pack(anchor="w")
        tk.Label(orta, text=f"🎯 {sev['gorev']}", fg="#475569", bg="#ffffff", font=("Arial", 9), wraplength=430, justify=tk.LEFT).pack(anchor="w", pady=(2, 0))
        self.canvas_sema = tk.Canvas(orta, bg="#f8fafc", highlightthickness=0)
        self.canvas_sema.pack(fill=tk.BOTH, expand=True, pady=4)

        bar = tk.Frame(orta, bg="#ffffff")
        bar.pack(fill=tk.X)
        self._dugme(bar, "↩ Sil", "#ef4444", self._son_adimi_sil, padx=8, pady=6).pack(side=tk.LEFT, padx=2)
        self._dugme(bar, "🔄 Sıfırla", "#64748b", self._semayi_temizle, padx=8, pady=6).pack(side=tk.LEFT, padx=2)
        self.btn_ipucu = self._dugme(bar, "", "#0ea5e9", self._ipucu_kullan, padx=8, pady=6)
        self.btn_ipucu.pack(side=tk.LEFT, padx=2)
        self.btn_kalkan = self._dugme(bar, "", "#7c3aed", self._kalkan_ac, padx=8, pady=6)
        self.btn_kalkan.pack(side=tk.LEFT, padx=2)
        self._dugme(bar, "▶ ÇALIŞTIR", "#10b981", self._semayi_test_et, font=("Arial", 10, "bold"), padx=14, pady=6).pack(side=tk.RIGHT, padx=2)
        self._powerup_etiketlerini_guncelle()

        sag = tk.Frame(govde, bg="#ffffff", padx=10, pady=10)
        sag.pack(side=tk.LEFT, fill=tk.BOTH, padx=(6, 0))
        tk.Label(sag, text=f"🎮 Biyom: {sev['biyom']}", fg="#0f172a", bg="#ffffff", font=("Arial", 10, "bold")).pack(anchor="w")
        self.canvas_sim = tk.Canvas(sag, bg=biyom["ground"], width=320, highlightthickness=0)
        self.canvas_sim.pack(fill=tk.BOTH, expand=True, pady=4)

        self._havuz_yenile()
        self._semayi_temizle(zorla=True)

    def _powerup_etiketlerini_guncelle(self):
        if hasattr(self, "btn_ipucu") and self.btn_ipucu.winfo_exists():
            self.btn_ipucu.config(text=f"💡 İpucu ({self.oyuncu['powerup_ipucu']})")
        if hasattr(self, "btn_kalkan") and self.btn_kalkan.winfo_exists():
            self.btn_kalkan.config(text=f"🛡️ Kalkan ({self.oyuncu['powerup_kalkan']})")

    def _havuz_yenile(self):
        for w in self.palet_frame.winfo_children():
            w.destroy()
        renkler = {"dikdortgen": "#3b82f6", "eskenar_dortgen": "#ef4444", "elips": "#10b981", "paralelkenar": "#f59e0b"}
        for metin, tip, _dogru in self.seviyeler[self.aktif_seviye_idx]["havuz"]:
            b = self._dugme(self.palet_frame, f"{metin}\n[{SEKIL_ADLARI[tip]}]", renkler[tip],
                            lambda m=metin, t=tip: self._sembole_tiklandi(m, t), font=("Arial", 8, "bold"), padx=4, pady=4)
            b.pack(fill=tk.X, pady=2)

    def _sembole_tiklandi(self, metin, tip):
        if self.animasyon_yuruyor:
            return
        if len(self.ogrenci_adimlari) >= MAKS_ADIM:
            self._notify("Dolu", f"En fazla {MAKS_ADIM} adım ekleyebilirsin.", "info")
            return
        self.ogrenci_adimlari.append((metin, tip))
        self._semayi_ciz()

    def _son_adimi_sil(self):
        if self.animasyon_yuruyor:
            return
        if self.ogrenci_adimlari:
            self.ogrenci_adimlari.pop()
            self._semayi_ciz()

    def _semayi_temizle(self, zorla=False):
        if self.animasyon_yuruyor and not zorla:
            return
        self.ogrenci_adimlari.clear()
        self.current_x, self.current_y = 135, 520
        self._semayi_ciz()
        self._labirenti_ciz()

    def _semayi_ciz(self, aktif_idx=-1):
        if not hasattr(self, "canvas_sema") or not self.canvas_sema.winfo_exists():
            return
        c = self.canvas_sema
        c.delete("all")
        cx, by, aralik = 210, 30, 56
        for i, (metin, tip) in enumerate(self.ogrenci_adimlari):
            cy = by + i * aralik
            vurgu = i == aktif_idx
            oc = "#facc15" if vurgu else "#cbd5e1"
            wv = 3.5 if vurgu else 1.5
            if i > 0:
                c.create_line(cx, by + (i - 1) * aralik + 16, cx, cy - 16, arrow=tk.LAST, width=2, fill="#94a3b8")
            if tip == "elips":
                c.create_oval(cx - 75, cy - 14, cx + 75, cy + 14, fill="#ecfdf5", outline=oc, width=wv)
                tc = "#047857"
            elif tip == "dikdortgen":
                c.create_rectangle(cx - 80, cy - 14, cx + 80, cy + 14, fill="#eff6ff", outline=oc, width=wv)
                tc = "#1d4ed8"
            elif tip == "eskenar_dortgen":
                c.create_polygon([cx, cy - 18, cx + 85, cy, cx, cy + 18, cx - 85, cy], fill="#fff1f2", outline=oc, width=wv)
                tc = "#b91c1c"
            else:
                c.create_polygon([cx - 65, cy - 14, cx + 80, cy - 14, cx + 65, cy + 14, cx - 80, cy + 14], fill="#fffbeb", outline=oc, width=wv)
                tc = "#b45309"
            c.create_text(cx, cy, text=metin, font=("Arial", 8, "bold"), fill=tc)

    # ---------------------------------------------------------------------
    # BÖLÜM GEOMETRİSİ (her bölüm kendi yolunu çizer)
    # ---------------------------------------------------------------------
    def _geometri(self, sev):
        if not sev["kosul_var_mi"]:
            ana = [(135, 520), (135, 400), (235, 400), (235, 270), (105, 270), (105, 130)]
            return {"ana": ana, "evet": [], "hayir": [], "hedef": (105, 110)}
        s = sev["evet_yon"]
        ana = [(135, 520), (135, 360)]
        evet = [(135, 360), (135 + 85 * s, 360), (135 + 85 * s, 240), (135 + 85 * s, 130)]
        hayir = [(135, 360), (135 - 85 * s, 360), (135 - 85 * s, 270)]
        return {"ana": ana, "evet": evet, "hayir": hayir, "hedef": (135 + 85 * s, 110)}

    def _labirenti_ciz(self):
        if not hasattr(self, "canvas_sim") or not self.canvas_sim.winfo_exists():
            return
        c = self.canvas_sim
        c.delete("all")
        sev = self.seviyeler[self.aktif_seviye_idx]
        biyom = BIYOM_TEMALARI[sev["biyom"]]
        g = self._geometri(sev)

        c.create_rectangle(0, 0, 320, 160, fill=biyom["sky"], outline="")
        c.create_rectangle(0, 160, 320, 700, fill=biyom["ground"], outline="")

        if sev["kosul_var_mi"]:
            s = sev["evet_yon"]
            c.create_line(*[v for p in g["ana"] for v in p], width=26, fill=biyom["road"], capstyle=tk.ROUND)
            c.create_line(*[v for p in g["evet"] for v in p], width=22, fill="#86efac", capstyle=tk.ROUND, joinstyle=tk.ROUND)
            c.create_line(*[v for p in g["hayir"] for v in p], width=18, fill="#fca5a5", capstyle=tk.ROUND)
            c.create_oval(110, 335, 160, 385, fill="#fef08a", outline="#ca8a04", width=2)
            c.create_text(135, 360, text="❓", font=("Arial", 12))
            c.create_text(135 + 45 * s, 343, text="EVET", font=("Arial", 8, "bold"), fill="#15803d")
            c.create_text(135 - 45 * s, 343, text="HAYIR", font=("Arial", 8, "bold"), fill="#b91c1c")
            c.create_text(135 - 85 * s, 255, text="⛔ Çıkmaz", font=("Arial", 7, "bold"), fill="#b91c1c")
        else:
            c.create_line(*[v for p in g["ana"] for v in p], width=26, fill=biyom["road"], capstyle=tk.ROUND, joinstyle=tk.ROUND)

        if sev["girdi_degeri"]:
            c.create_rectangle(8, 8, 200, 34, fill="#ffffff", outline="#94a3b8")
            c.create_text(14, 21, text=sev["girdi_degeri"], anchor="w", font=("Arial", 10, "bold"), fill="#0f172a")

        hx, hy = g["hedef"]
        c.create_polygon([hx - 30, hy + 6, hx, hy - 24, hx + 30, hy + 6], fill="#ef4444", outline="")
        c.create_rectangle(hx - 22, hy + 6, hx + 22, hy + 34, fill="#ffffff", outline="#cbd5e1")
        c.create_text(hx, hy + 46, text=sev["hedef"], font=("Arial", 8, "bold"), fill="#0f172a")

        self._ciz_karakter(c, self.current_x, self.current_y)

    def _ciz_karakter(self, canvas, cx, cy):
        canvas.create_line(cx - 5, cy + 12, cx - 5, cy + 22, width=3, fill="#1e293b", capstyle=tk.ROUND)
        canvas.create_line(cx + 5, cy + 12, cx + 5, cy + 22, width=3, fill="#1e293b", capstyle=tk.ROUND)
        if self.oyuncu["tur"] == "robot":
            canvas.create_rectangle(cx - 10, cy - 2, cx + 10, cy + 14, fill="#64748b", outline="#334155", width=2)
            canvas.create_rectangle(cx - 12, cy - 22, cx + 12, cy - 2, fill="#94a3b8", outline="#334155", width=2)
            canvas.create_oval(cx - 8, cy - 16, cx + 8, cy - 8, fill="#38bdf8", outline="")
        else:
            canvas.create_rectangle(cx - 10, cy - 2, cx + 10, cy + 14, fill=self.oyuncu["kiyafet"], outline="#1d4ed8", width=1.5)
            canvas.create_oval(cx - 12, cy - 22, cx + 12, cy - 2, fill="#fde047", outline="#ca8a04", width=1.5)
            canvas.create_oval(cx - 6, cy - 14, cx - 3, cy - 10, fill="#1e293b")
            canvas.create_oval(cx + 3, cy - 14, cx + 6, cy - 10, fill="#1e293b")
        sapka = self.oyuncu["sapka"]
        if sapka == "kirmizi":
            canvas.create_arc(cx - 13, cy - 26, cx + 13, cy - 12, start=0, extent=180, fill="#ef4444", outline="")
        elif sapka == "sihirbaz":
            canvas.create_polygon([cx - 15, cy - 20, cx, cy - 42, cx + 15, cy - 20], fill="#8b5cf6", outline="#facc15")
        elif sapka == "kask":
            canvas.create_oval(cx - 14, cy - 26, cx + 14, cy - 16, fill="#e2e8f0", outline="#94a3b8")
        canvas.create_text(cx, cy + 32, text=self.oyuncu["isim"], font=("Arial", 8, "bold"), fill="#0f172a")

    # =====================================================================
    # GÜÇ ARTIRICILAR
    # =====================================================================
    def _ipucu_kullan(self):
        if self.animasyon_yuruyor:
            return
        if self.oyuncu["powerup_ipucu"] <= 0:
            self._notify("İpucu Yok", "İpucu hakkın bitti. Yeni bölümleri bitirerek kazanabilirsin.", "warning")
            return
        hedef = self.seviyeler[self.aktif_seviye_idx]["dogru_adimlar"]
        adimlar = self.ogrenci_adimlari
        i = 0
        while i < len(adimlar) and i < len(hedef) and adimlar[i] == hedef[i]:
            i += 1
        if i >= len(hedef) and len(adimlar) == len(hedef):
            self._notify("Hazırsın!", "Şeman doğru görünüyor, ÇALIŞTIR'a bas.", "success")
            return
        if i >= len(hedef):
            mesaj = f"{len(hedef)}. adımdan sonraki fazla adımları sil."
        elif i < len(adimlar):
            mesaj = f"{i + 1}. adımda sorun var. Orada '{hedef[i][0]}' ({SEKIL_ADLARI[hedef[i][1]]}) olmalı."
        else:
            mesaj = f"Sıradaki ({i + 1}.) adım: '{hedef[i][0]}' ({SEKIL_ADLARI[hedef[i][1]]})."
        self.oyuncu["powerup_ipucu"] -= 1
        self._log_yaz("Ipucu")
        self._ilerleme_kaydet()
        self._powerup_etiketlerini_guncelle()
        self._notify("💡 İpucu", mesaj, "info")

    def _kalkan_ac(self):
        if self.animasyon_yuruyor:
            return
        if self.kalkan_aktif:
            self._notify("Kalkan", "Kalkan zaten aktif.", "info")
        elif self.oyuncu["powerup_kalkan"] <= 0:
            self._notify("Kalkan Yok", "Kalkan hakkın bitti. Bir bölümü 3 yıldızla bitirince kazanırsın.", "warning")
        else:
            self.oyuncu["powerup_kalkan"] -= 1
            self.kalkan_aktif = True
            self._ilerleme_kaydet()
            self._powerup_etiketlerini_guncelle()
            self._hud_guncelle()
            self._notify("🛡️ Kalkan Aktif", "Bir sonraki hatada can kaybetmeyeceksin.", "success")

    # =====================================================================
    # DOĞRULAMA
    # =====================================================================
    def _dogrula(self, sev):
        """Hata yoksa None, varsa (mesaj, hata_kodu) döndürür."""
        adimlar = self.ogrenci_adimlari
        hedef = sev["dogru_adimlar"]
        beklenen = {m: d for m, _g, d in sev["havuz"]}

        if adimlar[0] != ("BAŞLA", "elips"):
            return ("Algoritma 'BAŞLA' (Elips) ile başlamalıdır.", "Eksik_Baslangic")

        for metin, tip in adimlar:
            dogru = beklenen.get(metin)
            if dogru is None or tip == dogru:
                continue
            if dogru == "eskenar_dortgen":
                return (f"'{metin}' bir karardır! Eşkenar Dörtgen kullanılmalıdır.", "Kosulda_Yanlis_Geometri")
            if dogru == "paralelkenar":
                return (f"'{metin}' veri girişidir! Paralelkenar kullanılmalıdır.", "Girdide_Yanlis_Geometri")
            if dogru == "dikdortgen":
                return (f"'{metin}' bir eylemdir! Dikdörtgen kullanılmalıdır.", "Eylemde_Yanlis_Geometri")
            if dogru == "elips":
                kod = "Eksik_Baslangic" if metin == "BAŞLA" else "Eksik_Bitis"
                return (f"'{metin}' için Elips kullanılmalıdır.", kod)

        son_metin, son_tip = adimlar[-1]
        if son_tip != "elips" or "BİTİR" not in son_metin:
            return ("Algoritma bitiş sembolü (Elips) ile sonlandırılmalıdır.", "Eksik_Bitis")

        if adimlar != hedef:
            if any("HAYIR" in m for m, _t in adimlar):
                return ("HAYIR koluna saptın! Karakter çıkmaz sokağa girdi.", "Yanlis_Dal_Secimi")
            if len(adimlar) < len(hedef):
                return ("Algoritmada eksik adım var.", "Mantiksal_Sira_Hatasi")
            if len(adimlar) > len(hedef):
                return ("Algoritmada fazladan adım var.", "Mantiksal_Sira_Hatasi")
            return ("Şekiller doğru ama adımların sırası yolla uyuşmuyor.", "Mantiksal_Sira_Hatasi")
        return None

    def _semayi_test_et(self):
        if self.animasyon_yuruyor:
            return
        sev = self.seviyeler[self.aktif_seviye_idx]
        if not self.ogrenci_adimlari:
            self._notify("Eksik", "Önce algoritma adımlarını diz.", "warning")
            return
        sonuc = self._dogrula(sev)
        if sonuc:
            self._hata_ve_hedefli_soru(*sonuc)
            return
        self.animasyon_yuruyor = True
        g = self._geometri(sev)
        rota = g["ana"] + g["evet"][1:]
        self.current_x, self.current_y = rota[0]
        self._adim_adim_ilerle(rota, 0)

    def _adim_adim_ilerle(self, rota, adim):
        if adim < len(rota):
            self.current_x, self.current_y = rota[adim]
            if self.aktif_ekran == "oyun":
                n = len(self.ogrenci_adimlari)
                idx = round(adim * (n - 1) / max(1, len(rota) - 1))
                self._semayi_ciz(aktif_idx=idx)
                self._labirenti_ciz()
            self.root.after(300, lambda: self._adim_adim_ilerle(rota, adim + 1))
        else:
            if self.aktif_ekran == "oyun":
                self._semayi_ciz()
            self._bolum_tamamla()

    # =====================================================================
    # BÖLÜM SONU
    # =====================================================================
    def _bolum_tamamla(self):
        sev = self.seviyeler[self.aktif_seviye_idx]
        ilk = sev["yildiz"] == 0
        yildiz = 3 if self.hata_sayisi == 0 else (2 if self.hata_sayisi == 1 else 1)
        sev["yildiz"] = max(sev["yildiz"], yildiz)
        self._kilitleri_hesapla()

        notlar = []
        if ilk:
            self._puan_kazan(40)
            self.oyuncu["powerup_ipucu"] += 1
            notlar.append("+40 TP, +1 ipucu")
            if yildiz == 3:
                self.oyuncu["powerup_kalkan"] += 1
                notlar.append("+1 kalkan")
        else:
            notlar.append("tekrar: puan yok")

        if self.hata_sayisi == 0 and self.oyuncu["gunluk_gorev"] != self._bugun():
            self.oyuncu["gunluk_gorev"] = self._bugun()
            self._puan_kazan(30)
            notlar.append("günlük görev +30 TP")

        yeni = self._rozetleri_kontrol(sev)
        if yeni:
            notlar.append("Yeni rozet: " + ", ".join(yeni))

        self._log_yaz("Başarılı")
        self._ilerleme_kaydet()
        self._hud_guncelle()
        self._notify("BÖLÜM BİTTİ! 🏆", f"{sev['ad']} ({'⭐' * yildiz}) - " + "; ".join(notlar), "success")
        self.animasyon_yuruyor = False
        self.root.after(1200, lambda: self._mini_quiz_modalini_ac(ilk))

    def _rozetleri_kontrol(self, sev):
        yil = {s["id"]: s["yildiz"] for s in self.seviyeler}
        kosullar = {
            "ilk_adim": yil["bolum_1"] > 0,
            "hatasiz": self.hata_sayisi == 0,
            "karar_ustasi": sev["kosul_var_mi"],
            "fen_kasifi": yil["bolum_2"] > 0 and yil["bolum_3"] > 0,
            "mat_dehasi": yil["bolum_4"] > 0 and yil["bolum_5"] > 0,
        }
        yeni = []
        for rid, sart in kosullar.items():
            if sart and not self.rozetler[rid]["kazanildi"]:
                self.rozetler[rid]["kazanildi"] = True
                yeni.append(self.rozetler[rid]["ad"])
        return yeni

    # =====================================================================
    # HATA YÖNETİMİ VE HEDEFLİ TELAFİ
    # =====================================================================
    def _hata_ve_hedefli_soru(self, hata_mesaji, hata_kodu):
        self.hata_sayisi += 1
        kalkan_kullanildi = self.kalkan_aktif
        if self.kalkan_aktif:
            self.kalkan_aktif = False
        else:
            self.can -= 1
        self._hud_guncelle()
        self._log_yaz("Hata", hata_kodu)

        if self.can <= 0:
            self._bolum_basarisiz()
            return
        ek = "(Kalkanın seni korudu, can kaybetmedin)" if kalkan_kullanildi else "(1 can kaybettin)"
        self._notify("ENGEL ÇARPMASI!", f"{hata_mesaji} {ek}", "error")
        soru = random.choice(HATA_ODAKLI_SORULAR[hata_kodu])
        self.root.after(600, lambda: self._telafi_modalini_ac(soru, hata_kodu))

    def _bolum_basarisiz(self):
        self.animasyon_yuruyor = True
        self._log_yaz("Basarisiz")
        self._notify("CANLAR TÜKENDİ! 💀", "Bu deneme bitti. Bölüm yeniden başlıyor, bu sefer daha dikkatli!", "error")

        def yenile():
            self.can = BASLANGIC_CAN
            self.hata_sayisi = 0
            self.kalkan_aktif = False
            self.animasyon_yuruyor = False
            self._hud_guncelle()
            if self.aktif_ekran == "oyun":
                self._semayi_temizle()
        self.root.after(1800, yenile)

    def _secenekleri_karistir(self, secenekler):
        """İlk şık doğrudur. (metin, dogru_mu) listesini karıştırıp döndürür."""
        karma = [(s, i == 0) for i, s in enumerate(secenekler)]
        random.shuffle(karma)
        return karma

    def _modal_sor(self, renk, baslik, alt_baslik, bilgi, soru, karma, cevap_fonksiyonu, yukseklik=380):
        overlay = tk.Frame(self.root, bg="#000000")
        overlay.place(x=0, y=0, relwidth=1, relheight=1)
        card = tk.Frame(overlay, bg="#1e293b", padx=24, pady=20, highlightthickness=2, highlightbackground=renk)
        card.place(relx=0.5, rely=0.5, anchor="center", width=560, height=yukseklik)
        tk.Label(card, text=baslik, fg=renk, bg="#1e293b", font=("Arial", 12, "bold")).pack(anchor="w")
        tk.Label(card, text=alt_baslik, fg="#94a3b8", bg="#1e293b", font=("Arial", 8)).pack(anchor="w", pady=(0, 8))
        if bilgi:
            tk.Label(card, text=f"📘 Bilgi Kartı: {bilgi}", fg="#fde68a", bg="#312e81", font=("Arial", 9),
                     wraplength=500, justify=tk.LEFT, padx=8, pady=6).pack(fill=tk.X, pady=(0, 8))
        tk.Label(card, text=soru, fg="white", bg="#1e293b", font=("Arial", 10, "bold"), wraplength=500, justify=tk.LEFT).pack(anchor="w", pady=6)
        for i, (metin, dogru) in enumerate(karma):
            def sec(d=dogru):
                overlay.destroy()
                cevap_fonksiyonu(d)
            self._dugme(card, f"{'ABC'[i]}) {metin}", "#334155", sec, padx=12, pady=7, anchor="w").pack(fill=tk.X, pady=3)

    def _telafi_modalini_ac(self, soru_verisi, hata_kodu):
        soru, secenekler, aciklama = soru_verisi

        def cevapla(dogru):
            self._log_yaz("Telafi_Dogru" if dogru else "Telafi_Yanlis", hata_kodu)
            if dogru:
                self._notify("KAVRAM ANLAŞILDI! ⭐", aciklama, "success")
            else:
                self._notify("Tekrar Düşün", f"Doğrusu: {aciklama}", "warning")
        self._modal_sor("#ef4444", "⚠️ KAVRAM ENGELİ", "Hatanı telafi etmek için doğru seçeneği işaretle:",
                        "", soru, self._secenekleri_karistir(secenekler), cevapla, yukseklik=340)

    def _mini_quiz_modalini_ac(self, ilk):
        sev = self.seviyeler[self.aktif_seviye_idx]
        soru, secenekler, aciklama = sev["mini_test"]

        def cevapla(dogru):
            self._log_yaz("MiniTest_Dogru" if dogru else "MiniTest_Yanlis")
            if dogru:
                if ilk:
                    self._puan_kazan(20)
                    self._ilerleme_kaydet()
                    self._hud_guncelle()
                self._notify("MÜKEMMEL! 🌟", "Doğru!" + (" (+20 Bonus TP)" if ilk else " (tekrar: bonus yok)"), "success")
            else:
                self._notify("Yanlış Cevap", f"Doğrusu: {aciklama}", "warning")
            self._ekrani_ac_animasyonlu(self._harita_ekrani_icerik)

        self._modal_sor("#38bdf8", "🧠 BÖLÜM SONU MİNİ TEST", "Bilgi kartını oku ve soruyu yanıtla:",
                        sev["bilgi"], soru, self._secenekleri_karistir(secenekler), cevapla, yukseklik=430)

    # =====================================================================
    # BİLDİRİM VE ANİMASYON DÖNGÜSÜ
    # =====================================================================
    def _notify(self, baslik, mesaj, tip="info"):
        if self.toast is not None and self.toast.winfo_exists():
            self.toast.destroy()
        renk = {"success": "#10b981", "error": "#ef4444", "warning": "#f59e0b"}.get(tip, "#3b82f6")
        toast = tk.Frame(self.root, bg=renk, padx=2, pady=2)
        inner = tk.Frame(toast, bg="#1e293b", padx=12, pady=8)
        inner.pack(fill=tk.BOTH, expand=True)
        tk.Label(inner, text=baslik, fg=renk, bg="#1e293b", font=("Arial", 9, "bold")).pack(anchor="w")
        tk.Label(inner, text=mesaj, fg="white", bg="#1e293b", font=("Arial", 8), wraplength=290, justify=tk.LEFT).pack(anchor="w")
        pw = self.root.winfo_width() or 1340
        ph = self.root.winfo_height() or 900
        toast.place(x=pw - 340, y=ph - 120, width=320, height=100)
        toast.lift()
        self.toast = toast
        self.root.after(4000, lambda t=toast: t.destroy() if t.winfo_exists() else None)

    def _genel_animasyon_dongusu(self):
        """Harita nabız animasyonu (~20 kare/sn)."""
        self.pulse += 0.15
        if self.aktif_ekran == "harita":
            self._harita_adalarini_ciz()
        self.root.after(50, self._genel_animasyon_dongusu)


if __name__ == "__main__":
    pencere = tk.Tk()
    app = AlgoritmikDunyaOyunu(pencere)
    pencere.mainloop()
