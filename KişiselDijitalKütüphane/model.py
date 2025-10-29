import sqlite3
import bcrypt

# -------------------- Kitap Sınıfları --------------------

class Kitap:
    def __init__(self, baslik, yazar, yay_yili, yayinci=None, kitap_id=None):
        self.kitap_id = kitap_id
        self.baslik = baslik
        self.yazar = yazar
        self.yay_yili = int(yay_yili) if yay_yili and str(yay_yili).isdigit() else None
        self.yayinci = yayinci

    def to_list(self):
        return [self.baslik, self.yazar, self.yay_yili, self.yayinci or "", "", "", "", "", ""]

    def to_row_data(self):
        return [
            str(self.kitap_id) if self.kitap_id else "-",
            self.baslik,
            self.yazar,
            str(self.yay_yili) if self.yay_yili else "-",
            "Temel",
            self.yayinci or "-",
            "-", "-", "-", "-"
        ]

class BasiliKitap(Kitap):
    def __init__(self, baslik, yazar, yay_yili, raf_konumu=None, sayfa_sayisi=None, yayinci=None, kitap_id=None):
        super().__init__(baslik, yazar, yay_yili, yayinci, kitap_id)
        self.raf_konumu = raf_konumu
        self.sayfa_sayisi = int(sayfa_sayisi) if sayfa_sayisi and str(sayfa_sayisi).isdigit() else None

    def to_list(self):
        return [
            self.baslik, self.yazar, self.yay_yili, self.yayinci or "",
            self.raf_konumu or "", self.sayfa_sayisi or "", "", "", ""
        ]

    def to_row_data(self):
        data = super().to_row_data()
        data[4] = "Basılı"
        data[6] = self.raf_konumu or "-"
        data[7] = str(self.sayfa_sayisi) if self.sayfa_sayisi else "-"
        return data

class EKitap(Kitap):
    def __init__(self, baslik, yazar, yay_yili, dosya_yolu=None, dosya_formati=None, yayinci=None, kitap_id=None):
        super().__init__(baslik, yazar, yay_yili, yayinci, kitap_id)
        self.dosya_yolu = dosya_yolu
        self.dosya_formati = dosya_formati

    def to_list(self):
        return [
            self.baslik, self.yazar, self.yay_yili, self.yayinci or "",
            "", "", self.dosya_yolu or "", self.dosya_formati or ""
        ]

    def to_row_data(self):
        data = super().to_row_data()
        data[4] = "E-Kitap"
        data[8] = self.dosya_yolu or "-"
        data[9] = self.dosya_formati or "-"
        return data

# -------------------- Veritabanı Sınıfı --------------------

class KutuphaneDB:
    def __init__(self, db_name="kutuphane.db"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.tablo_olustur()
        self.kullanici_tablosu_olustur()

    def __del__(self):
        try:
            if hasattr(self, 'conn') and self.conn:
                self.conn.close()
        except Exception as e:
            print(f"Veritabanı kapatma hatası: {e}")

    def tablo_olustur(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS kitaplar (
                id INTEGER PRIMARY KEY,
                tur TEXT NOT NULL,
                baslik TEXT NOT NULL,
                yazar TEXT NOT NULL,
                yay_yili INTEGER,
                yayinci TEXT,
                raf_konumu TEXT,
                sayfa_sayisi INTEGER,
                dosya_yolu TEXT,
                dosya_formati TEXT
            )
        """)
        self.conn.commit()

    def kitap_ekle(self, kitap_nesnesi):
        tur = "Basili" if isinstance(kitap_nesnesi, BasiliKitap) else "EKitap" if isinstance(kitap_nesnesi, EKitap) else "Temel"
        try:
            self.cursor.execute("""
                INSERT INTO kitaplar VALUES (NULL, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                tur,
                kitap_nesnesi.baslik,
                kitap_nesnesi.yazar,
                kitap_nesnesi.yay_yili,
                kitap_nesnesi.yayinci,
                getattr(kitap_nesnesi, 'raf_konumu', None),
                getattr(kitap_nesnesi, 'sayfa_sayisi', None),
                getattr(kitap_nesnesi, 'dosya_yolu', None),
                getattr(kitap_nesnesi, 'dosya_formati', None)
            ))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Veritabanına ekleme hatası: {e}")
            return False
    def kitap_sil(self, kitap_id):
        try:
            self.cursor.execute("DELETE FROM kitaplar WHERE id = ?", (kitap_id,))
            self.conn.commit()
            return True
        except Exception as e:
            print("Silme hatası:", e)
            return False
    def kitap_guncelle(self, kitap: dict):
        if not kitap.get("id"):
            print("Güncelleme hatası: kitap ID eksik.")
            return False
        try:
            self.cursor.execute("""
                UPDATE kitaplar SET
                    baslik = ?, yazar = ?, yay_yili = ?, yayinci = ?,
                    tur = ?, raf_konumu = ?, sayfa_sayisi = ?,
                    dosya_yolu = ?, dosya_formati = ?
                WHERE id = ?
            """, (
                kitap.get("baslik"),
                kitap.get("yazar"),
                kitap.get("yayinyili"),
                kitap.get("yayinci"),
                kitap.get("tur"),
                kitap.get("raf"),
                kitap.get("sayfa"),
                kitap.get("dosya_yolu"),
                kitap.get("format"),
                kitap.get("id")
            ))
            self.conn.commit()
            return True
        except Exception as e:
            print("Güncelleme hatası:", e)
            return False

    def kitap_getir(self, kitap_id):
        self.cursor.execute("SELECT * FROM kitaplar WHERE id = ?", (kitap_id,))
        satir = self.cursor.fetchone()
        if not satir:
            return None
        return {
            "id": satir[0],
            "tur": satir[1],
            "baslik": satir[2],
            "yazar": satir[3],
            "yayinyili": satir[4],
            "yayinci": satir[5],
            "raf": satir[6],
            "sayfa": satir[7],
            "dosya_yolu": satir[8],
            "format": satir[9]
        }

    def tum_kitaplari_cek(self):
        self.cursor.execute("SELECT * FROM kitaplar ORDER BY id DESC")
        return [self.kitap_factory(k) for k in self.cursor.fetchall()]

    def kitap_ara(self, terim):
        self.cursor.execute("""
            SELECT * FROM kitaplar
            WHERE baslik LIKE ? OR yazar LIKE ? OR yayinci LIKE ?
        """, (f"%{terim}%", f"%{terim}%", f"%{terim}%"))
        return [self.kitap_factory(k) for k in self.cursor.fetchall()]

    def kitap_factory(self, k):
        (kitap_id, tur, baslik, yazar, yay_yili, yayinci, raf_konumu, sayfa_sayisi, dosya_yolu, dosya_formati) = k
        tur = tur.strip().lower()
        if tur in ["basili", "basılı kitap"]:
            return BasiliKitap(baslik, yazar, yay_yili, raf_konumu, sayfa_sayisi, yayinci, kitap_id)
        elif tur in ["ekitap", "e-kitap"]:
            return EKitap(baslik, yazar, yay_yili, dosya_yolu, dosya_formati, yayinci, kitap_id)
        return Kitap(baslik, yazar, yay_yili, yayinci, kitap_id)
    def sifre_sifirla(self, kullanici_adi, cevap, yeni_sifre):
        if not self.guvenlik_cevabi_kontrol(kullanici_adi, cevap):
            return False
        return self.sifre_guncelle(kullanici_adi, yeni_sifre)
    def kullanici_tablosu_olustur(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS kullanicilar (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kullanici_adi TEXT UNIQUE NOT NULL,
                sifre_hash TEXT NOT NULL,
                rol TEXT NOT NULL,
                guvenlik_sorusu TEXT,
                guvenlik_cevabi TEXT
            )
        """)
        self.conn.commit()

    def kullanici_ekle(self, kullanici_adi, sifre, rol="kullanici", guvenlik_sorusu=None, guvenlik_cevabi=None):
        sifre_hash = bcrypt.hashpw(sifre.encode(), bcrypt.gensalt())
        try:
            self.cursor.execute("""
                INSERT INTO kullanicilar (kullanici_adi, sifre_hash, rol, guvenlik_sorusu, guvenlik_cevabi)
                VALUES (?, ?, ?, ?, ?)
            """, (kullanici_adi, sifre_hash, rol, guvenlik_sorusu, guvenlik_cevabi))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return "kullanici_var"
        except Exception as e:
            print("Kullanıcı ekleme hatası:", e)
            return "hata"

    def giris_kontrol(self, kullanici_adi, sifre=None, bypass=False):
        self.cursor.execute("""
            SELECT sifre_hash, rol FROM kullanicilar WHERE kullanici_adi = ?
        """, (kullanici_adi,))
        sonuc = self.cursor.fetchone()
        if sonuc:
            sifre_hash, rol = sonuc
            if bypass:
                return rol
            if sifre and bcrypt.checkpw(sifre.encode(), sifre_hash):
                return rol
        return None

    def guvenlik_sorusunu_getir(self, kullanici_adi):
        self.cursor.execute("SELECT guvenlik_sorusu FROM kullanicilar WHERE kullanici_adi = ?", (kullanici_adi,))
        sonuc = self.cursor.fetchone()
        return sonuc[0] if sonuc and sonuc[0] else None

    def guvenlik_cevabi_kontrol(self, kullanici_adi, cevap):
        self.cursor.execute("SELECT guvenlik_cevabi FROM kullanicilar WHERE kullanici_adi = ?", (kullanici_adi,))
        sonuc = self.cursor.fetchone()
        if sonuc and sonuc[0]:
            return cevap.strip().lower() == sonuc[0].strip().lower()
        return False

    def sifre_guncelle(self, kullanici_adi, yeni_sifre):
        try:
            yeni_hash = bcrypt.hashpw(yeni_sifre.encode(), bcrypt.gensalt())
            self.cursor.execute("""
                UPDATE kullanicilar SET sifre_hash = ? WHERE kullanici_adi = ?
            """, (yeni_hash, kullanici_adi))
            self.conn.commit()
            return True
        except Exception as e:
            print("Şifre güncelleme hatası:", e)
            return False    
    def toplam_kitap_sayisi(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM kitaplar")
        return cursor.fetchone()[0]

    def kitap_tur_dagilimi(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT tur, COUNT(*) FROM kitaplar GROUP BY tur")
        return dict(cursor.fetchall())

    def en_populer_yazar(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT yazar, COUNT(*) as adet FROM kitaplar GROUP BY yazar ORDER BY adet DESC LIMIT 1")
        return cursor.fetchone()
    def kitap_filtrele(self, yazar=None, tur=None, yil_min=None, yil_max=None):
        query = "SELECT * FROM kitaplar WHERE 1=1"
        params = []

        if yazar:
            query += " AND yazar LIKE ?"
            params.append(f"%{yazar}%")
        if tur:
            query += " AND tur = ?"
            params.append(tur)
        if yil_min:
            query += " AND yay_yili >= ?"
            params.append(yil_min)
        if yil_max:
            query += " AND yay_yili <= ?"
            params.append(yil_max)

        cursor = self.conn.cursor()
        cursor.execute(query, params)
        return cursor.fetchall()
    def ortalama_sayfa_sayisi(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT AVG(sayfa_sayisi) FROM kitaplar WHERE sayfa_sayisi IS NOT NULL")
        return round(cursor.fetchone()[0] or 0)

    def yillara_gore_dagilim(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT yay_yili, COUNT(*) FROM kitaplar GROUP BY yay_yili ORDER BY yay_yili")
        return cursor.fetchall()