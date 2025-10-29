from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QDialog, QGroupBox, QGridLayout, QLabel,
    QComboBox, QFileDialog, QMessageBox,QCheckBox,QSpinBox,QFormLayout,QToolButton
)
import bcrypt
from PyQt6.QtCore import pyqtSignal, Qt
from utils import giris_logla,oturumu_kaydet,oturumu_temizle,oturumu_yukle
from brute_force import engel_durumu, engel_arttir
from istatistik_panel import IstatistikPaneli
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from PyQt6.QtWidgets import QFileDialog

class MainWindow(QMainWindow):
    def __init__(self,db, controller, rol="kullanici"):
        
        super().__init__()
        self.controller = controller
        self.rol = rol
        self.db = db

        
        self.setWindowTitle("Kütüphane Yöneticisi")
        self.setGeometry(100, 100, 1000, 600)
        self.init_ui()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # 🔹 Arama ve Üst Butonlar
        self.in_arama = QLineEdit()
        self.btn_ara = QPushButton("Ara")
        self.btn_ekle = QPushButton("Yeni Kitap Ekle")
        self.btn_sil = QPushButton("Kitap Sil")
        self.btn_guncelle = QPushButton("Kitap Güncelle")
        self.btn_istatistik = QPushButton("İstatistikleri Göster")
        self.btn_pdf = QPushButton("Kitapları PDF Olarak Kaydet")
        self.btn_cikis = QPushButton("Çıkış Yap")

        bar = QHBoxLayout()
        bar.addWidget(self.in_arama)
        bar.addWidget(self.btn_ara)
        bar.addWidget(self.btn_ekle)
        bar.addWidget(self.btn_sil)
        bar.addWidget(self.btn_guncelle)
        bar.addStretch()
        bar.addWidget(self.btn_istatistik)
        bar.addWidget(self.btn_pdf)
        bar.addWidget(self.btn_cikis)
        layout.addLayout(bar)

        # 🔹 Filtre Paneli Aç/Kapa Butonu
        self.btn_filtre_toggle = QToolButton()
        self.btn_filtre_toggle.setText("🔍 Filtreyi Göster")
        self.btn_filtre_toggle.setCheckable(True)
        self.btn_filtre_toggle.setChecked(False)
        self.btn_filtre_toggle.clicked.connect(self.toggle_filtre_paneli)
        layout.addWidget(self.btn_filtre_toggle)

        # 🔹 Gelişmiş Filtre Paneli
        self.filtre_paneli = QGroupBox("Gelişmiş Filtreleme")
        self.filtre_paneli.setVisible(False)

        self.filtre_yazar = QLineEdit()
        self.filtre_tur = QComboBox()
        self.filtre_tur.addItems(["", "Roman", "Bilim", "Tarih", "Felsefe"])
        self.filtre_yil_min = QSpinBox(); self.filtre_yil_min.setRange(1900, 2100)
        self.filtre_yil_max = QSpinBox(); self.filtre_yil_max.setRange(1900, 2100)
        self.filtre_btn = QPushButton("Filtrele")
        self.filtre_btn.clicked.connect(self.filtrele_kitaplar)

        filtre_layout = QFormLayout()
        filtre_layout.addRow("Yazar:", self.filtre_yazar)
        filtre_layout.addRow("Tür:", self.filtre_tur)
        filtre_layout.addRow("Yıl Min:", self.filtre_yil_min)
        filtre_layout.addRow("Yıl Max:", self.filtre_yil_max)
        filtre_layout.addRow(self.filtre_btn)
        self.filtre_paneli.setLayout(filtre_layout)
        layout.addWidget(self.filtre_paneli)

        # 🔹 Kitap Tablosu
        self.table = QTableWidget()
        self.table.setColumnCount(10)
        self.table.setHorizontalHeaderLabels([
            "ID", "Başlık", "Yazar", "Yıl", "Tür",
            "Yayıncı", "Raf", "Sayfa", "Dosya", "Format"
        ])
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)

        # 🔹 Buton İşlevleri
        self.btn_ekle.clicked.connect(self.controller.kitap_ekle_diyalogunu_goster)
        self.btn_ara.clicked.connect(self.ara_tiklandi)
        self.in_arama.returnPressed.connect(self.ara_tiklandi)
        self.btn_pdf.clicked.connect(lambda: self.kitap_listesini_pdf_yazdir(self.db.kitap_filtrele()))
        self.btn_cikis.clicked.connect(self.cikis_yap)
        self.btn_istatistik.clicked.connect(self.istatistik_goster)
        self.btn_sil.clicked.connect(self.kitap_sil)
        self.btn_guncelle.clicked.connect(self.kitap_guncelle)

        # 🔐 Yetki Kontrolü
        self.btn_sil.setEnabled(self.rol == "admin")
        self.btn_guncelle.setEnabled(self.rol == "admin")
        
    def ara_tiklandi(self):
        terim = self.in_arama.text().strip()
        self.controller.kitap_ara(terim)
    def filtrele_kitaplar(self):
        yazar = self.filtre_yazar.text()
        tur = self.filtre_tur.currentText()
        yil_min = self.filtre_yil_min.value()
        yil_max = self.filtre_yil_max.value()

        kitaplar = self.db.kitap_filtrele(yazar, tur, yil_min, yil_max)
        self.kitaplari_goster(kitaplar)    
    def kitap_sil(self):
        secili = self.table.currentRow()
        if secili < 0:
            QMessageBox.warning(self, "Uyarı", "Lütfen silmek için bir kitap seçin.")
            return
        item = self.table.item(secili, 0)
        if not item:
            QMessageBox.warning(self, "Hata", "Seçilen satırda kitap ID bulunamadı.")
            return
        kitap_id = item.text()
        self.controller.kitap_sil(kitap_id)
    def toggle_filtre_paneli(self):
        durum = self.btn_filtre_toggle.isChecked()
        self.filtre_paneli.setVisible(durum)
        self.btn_filtre_toggle.setText("🔍 Filtreyi Gizle" if durum else "🔍 Filtreyi Göster")
    def kitap_guncelle(self):
        secili = self.table.currentRow()
        if secili < 0:
            QMessageBox.warning(self, "Uyarı", "Lütfen güncellemek için bir kitap seçin.")
            return
        kitap_id = self.table.item(secili, 0).text()
        self.controller.kitap_guncelle_diyalog(kitap_id)
    def cikis_yap(self):
        from controller import oturumu_temizle
        oturumu_temizle()
        QMessageBox.information(self, "Çıkış", "Oturum kapatıldı. Uygulama yeniden başlatılmalı.")
        self.close()
    def kitaplari_goster(self, kitaplar):
        self.table.setRowCount(0)
        sutun_sayisi = self.table.columnCount()

        for kitap in kitaplar:
            # Eğer veri sırası karışıksa, yeniden sırala:
            # Örnek: kitap = (baslik, tur, yazar, format, yay_yili, ...)
            # Doğru sıralama: (id, baslik, yazar, yay_yili, tur, yayinci, raf, sayfa, dosya, format)
            kitap_duzenli = (
                kitap[0],  # ID
                kitap[1],  # Başlık
                kitap[2],  # Yazar
                kitap[3],  # Yıl
                kitap[4],  # Tür
                kitap[5],  # Yayıncı
                kitap[6],  # Raf
                kitap[7],  # Sayfa
                kitap[8],  # Dosya
                kitap[9],  # Format
            )

            satir = self.table.rowCount()
            self.table.insertRow(satir)

            for i in range(sutun_sayisi):
                veri = kitap_duzenli[i] if i < len(kitap_duzenli) else ""
                item = QTableWidgetItem(str(veri))
                self.table.setItem(satir, i, item)
    def kitap_listesini_pdf_yazdir(self, kitaplar):
        dosya_yolu, _ = QFileDialog.getSaveFileName(self, "PDF olarak kaydet", "", "PDF Files (*.pdf)")
        if not dosya_yolu:
            return

        c = canvas.Canvas(dosya_yolu, pagesize=A4)
        c.setFont("Helvetica", 10)
        c.drawString(50, 800, "📚 Kitap Listesi")
        y = 780

        for kitap in kitaplar:
            metin = f"{kitap[1]} - {kitap[2]} ({kitap[3]})"  # Başlık - Yazar (Yıl)
            c.drawString(50, y, metin)
            y -= 15
            if y < 50:
                c.showPage()
                c.setFont("Helvetica", 10)
                y = 800

        c.save()
    def tabloyu_doldur(self, kitaplar):
        self.table.setRowCount(len(kitaplar))
        for i, kitap in enumerate(kitaplar):
            satir = kitap.to_row_data()
            for j, val in enumerate(satir):
                item = QTableWidgetItem(str(val))
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.table.setItem(i, j, item)
            
    def grafik_goster(self, yillar):
        import matplotlib.pyplot as plt

        yillar_listesi = [str(y[0]) for y in yillar]
        adetler = [y[1] for y in yillar]

        plt.figure(figsize=(8, 4))
        plt.bar(yillar_listesi, adetler, color="skyblue")
        plt.title("Yıllara Göre Kitap Dağılımı")
        plt.xlabel("Yayın Yılı")
        plt.ylabel("Kitap Sayısı")
        plt.tight_layout()
        plt.show()    
    def istatistik_goster(self):
        panel = IstatistikPaneli(self.db, self)
        panel.exec()
class GirisFormu(QDialog):
    giris_yapildi = pyqtSignal(str)

    def __init__(self, db):
        super().__init__()
        self.db = db
        self.setWindowTitle("Giriş Yap")
        layout = QVBoxLayout(self)

        self.in_kullanici = QLineEdit()
        self.in_sifre = QLineEdit()
        self.in_sifre.setEchoMode(QLineEdit.EchoMode.Password)

        self.btn_giris = QPushButton("Giriş Yap")
        self.btn_kayit = QPushButton("Kayıt Ol")
        self.btn_sifremi_unuttum = QPushButton("Şifremi Unuttum")
        self.chk_hatirla = QCheckBox("Beni Hatırla")

        layout.addWidget(QLabel("Kullanıcı Adı:"))
        layout.addWidget(self.in_kullanici)
        layout.addWidget(QLabel("Şifre:"))
        layout.addWidget(self.in_sifre)
        layout.addWidget(self.btn_giris)
        layout.addWidget(self.btn_kayit)
        layout.addWidget(self.btn_sifremi_unuttum)
        layout.addWidget(self.chk_hatirla)

        self.btn_giris.clicked.connect(self.giris_kontrol)
        self.btn_kayit.clicked.connect(self.kayit_ekrani_ac)
        self.btn_sifremi_unuttum.clicked.connect(self.sifre_sifirla)

    def giris_kontrol(self):
        kullanici = self.in_kullanici.text().strip()
        sifre = self.in_sifre.text().strip()

        if engel_durumu(kullanici):
            QMessageBox.critical(self, "Engellendiniz", "Çok fazla hatalı deneme yaptınız. Lütfen birkaç dakika sonra tekrar deneyin.")
            return

        rol = self.db.giris_kontrol(kullanici, sifre)

        from utils import giris_logla

        if rol:
            giris_logla(kullanici, basarili=True)
            if self.chk_hatirla.isChecked():
                from controller import oturumu_kaydet
                oturumu_kaydet(kullanici)
            self.giris_yapildi.emit(rol)
            self.accept()
        else:
            giris_logla(kullanici, basarili=False)
            engel_arttir(kullanici)
            QMessageBox.warning(self, "Hatalı Giriş", "Kullanıcı adı veya şifre yanlış.")
    def kayit_ekrani_ac(self):
        from view import KayitFormu
        form = KayitFormu(self.db)
        form.exec()
   
    def sifre_sifirla(self):
        from view import SifreSifirlaFormu
        form = SifreSifirlaFormu(self.db)
        form.exec()


class KayitFormu(QDialog):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.setWindowTitle("Kayıt Ol")
        layout = QVBoxLayout(self)

        self.in_kullanici = QLineEdit()
        self.in_sifre = QLineEdit()
        self.in_sifre.setEchoMode(QLineEdit.EchoMode.Password)
        self.in_soru = QLineEdit()
        self.in_cevap = QLineEdit()

        layout.addWidget(QLabel("Yeni Kullanıcı Adı:"))
        layout.addWidget(self.in_kullanici)
        layout.addWidget(QLabel("Şifre:"))
        layout.addWidget(self.in_sifre)
        layout.addWidget(QLabel("Güvenlik Sorusu (ör. En sevdiğiniz kitap):"))
        layout.addWidget(self.in_soru)
        layout.addWidget(QLabel("Cevap:"))
        layout.addWidget(self.in_cevap)

        self.btn_kaydet = QPushButton("Hesap Oluştur")
        self.btn_kaydet.clicked.connect(self.kayit_ol)
        layout.addWidget(self.btn_kaydet)
    def sifre_guvenli_mi(self,sifre: str) -> bool:
        return (
            len(sifre) >= 6 and
            any(c.isalpha() for c in sifre) and
            any(c.isdigit() for c in sifre)
        )

    def kayit_ol(self):
        kullanici = self.in_kullanici.text().strip()
        sifre = self.in_sifre.text().strip()
        soru = self.in_soru.text().strip()
        cevap = self.in_cevap.text().strip()

        if not kullanici or not sifre or not soru or not cevap:
            QMessageBox.warning(self, "Eksik Bilgi", "Tüm alanlar zorunludur.")
            return

        if not self.sifre_guvenli_mi(sifre):
            QMessageBox.warning(self, "Zayıf Şifre", "Şifre en az 6 karakter olmalı ve hem harf hem rakam içermelidir.")
            return

        sonuc = self.db.kullanici_ekle(
            kullanici, sifre,
            rol="kullanici",
            guvenlik_sorusu=soru,
            guvenlik_cevabi=cevap
        )

        if sonuc is True:
            QMessageBox.information(self, "Başarılı", "Kayıt tamamlandı. Giriş yapabilirsiniz.")
            self.accept()
        elif sonuc == "kullanici_var":
            QMessageBox.critical(self, "Hata", "Bu kullanıcı adı zaten kayıtlı.")
        else:
            QMessageBox.critical(self, "Hata", "Kayıt sırasında beklenmeyen bir hata oluştu.")
# -------------------- Şifre Sıfırlama Formu --------------------   

class SifreSifirlaFormu(QDialog):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.setWindowTitle("Şifremi Unuttum")
        layout = QVBoxLayout(self)

        self.in_kullanici = QLineEdit()
        self.lbl_soru = QLabel("")
        self.in_cevap = QLineEdit()
        self.in_yeni_sifre = QLineEdit()
        self.in_yeni_sifre.setEchoMode(QLineEdit.EchoMode.Password)

        self.btn_sorgula = QPushButton("Soru Getir")
        self.btn_sifirla = QPushButton("Şifreyi Sıfırla")

        self.btn_sorgula.clicked.connect(self.soru_getir)
        self.btn_sifirla.clicked.connect(self.sifre_degistir)

        layout.addWidget(QLabel("Kullanıcı Adı:"))
        layout.addWidget(self.in_kullanici)
        layout.addWidget(self.btn_sorgula)
        layout.addWidget(self.lbl_soru)
        layout.addWidget(QLabel("Cevap:"))
        layout.addWidget(self.in_cevap)
        layout.addWidget(QLabel("Yeni Şifre:"))
        layout.addWidget(self.in_yeni_sifre)
        layout.addWidget(self.btn_sifirla)

    def soru_getir(self):
        kullanici = self.in_kullanici.text().strip()
        soru = self.db.guvenlik_sorusunu_getir(kullanici)
        if soru:
            self.lbl_soru.setText(f"Güvenlik Sorusu: {soru}")
        else:
            QMessageBox.warning(self, "Hata", "Kullanıcı bulunamadı.")

    def sifre_degistir(self):
        kullanici = self.in_kullanici.text().strip()
        cevap = self.in_cevap.text().strip()
        yeni_sifre = self.in_yeni_sifre.text().strip()

        if not kullanici or not cevap or not yeni_sifre:
            QMessageBox.warning(self, "Eksik Bilgi", "Tüm alanlar doldurulmalıdır.")
            return

        if self.db.sifre_sifirla(kullanici, cevap, yeni_sifre):
            QMessageBox.information(self, "Başarılı", "Şifre güncellendi.")
            self.accept()
        else:
            QMessageBox.critical(self, "Hata", "Cevap yanlış veya işlem başarısız.")

# -------------------- Kitap Ekleme Formu --------------------


class KitapEkleFormu(QDialog):
    kitap_eklendi = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Yeni Kitap Ekle")
        layout = QVBoxLayout()
        self.setLayout(layout)
        self.init_ui(layout)

    def init_ui(self, layout):
        # 📚 Ortak Bilgiler
        grup_ortak = QGroupBox("Ortak Bilgiler")
        grid_ortak = QGridLayout()
        grup_ortak.setLayout(grid_ortak)

        self.in_baslik = QLineEdit()
        self.in_yazar = QLineEdit()
        self.in_yayinyili = QLineEdit()
        self.in_yayinci = QLineEdit()

        grid_ortak.addWidget(QLabel("Başlık:"), 0, 0)
        grid_ortak.addWidget(self.in_baslik, 0, 1)
        grid_ortak.addWidget(QLabel("Yazar:"), 1, 0)
        grid_ortak.addWidget(self.in_yazar, 1, 1)
        grid_ortak.addWidget(QLabel("Yayın Yılı:"), 2, 0)
        grid_ortak.addWidget(self.in_yayinyili, 2, 1)
        grid_ortak.addWidget(QLabel("Yayıncı:"), 3, 0)
        grid_ortak.addWidget(self.in_yayinci, 3, 1)

        layout.addWidget(grup_ortak)

        # 📘 Tür Seçimi
        tur_bar = QHBoxLayout()
        tur_bar.addWidget(QLabel("Tür:"))
        self.combo_tur = QComboBox()
        self.combo_tur.addItems(["Basılı Kitap", "E-Kitap"])
        self.combo_tur.currentIndexChanged.connect(self.tur_degisti)
        tur_bar.addWidget(self.combo_tur)
        layout.addLayout(tur_bar)

        # 🧩 Türe Özgü Bilgiler
        self.grup_ozel = QGroupBox("Türe Özgü Bilgiler")
        self.grid_ozel = QGridLayout()
        self.grup_ozel.setLayout(self.grid_ozel)
        layout.addWidget(self.grup_ozel)

        self.lbl_raf = QLabel("Raf Konumu:")
        self.in_raf = QLineEdit()
        self.lbl_sayfa = QLabel("Sayfa Sayısı:")
        self.in_sayfa = QLineEdit()

        self.lbl_yol = QLabel("Dosya Yolu:")
        self.in_yol = QLineEdit()
        self.btn_dosya = QPushButton("Dosya Seç")
        self.btn_dosya.clicked.connect(self.dosya_sec)
        self.lbl_format = QLabel("Dosya Formatı:")
        self.in_format = QLineEdit()

        self.grid_ozel.addWidget(self.lbl_raf, 0, 0)
        self.grid_ozel.addWidget(self.in_raf, 0, 1)
        self.grid_ozel.addWidget(self.lbl_sayfa, 1, 0)
        self.grid_ozel.addWidget(self.in_sayfa, 1, 1)
        self.grid_ozel.addWidget(self.lbl_yol, 2, 0)
        self.grid_ozel.addWidget(self.in_yol, 2, 1)
        self.grid_ozel.addWidget(self.btn_dosya, 2, 2)
        self.grid_ozel.addWidget(self.lbl_format, 3, 0)
        self.grid_ozel.addWidget(self.in_format, 3, 1)

        # Başlangıçta türe göre alanları ayarla
        self.tur_degisti(0)

        # ✅ Kaydet Butonu
        self.btn_kaydet = QPushButton("Kaydet")
        self.btn_kaydet.clicked.connect(self.kaydet)
        layout.addWidget(self.btn_kaydet)

    def tur_degisti(self, index):
        is_basili = index == 0
        is_ekitap = index == 1

        self.lbl_raf.setVisible(is_basili)
        self.in_raf.setVisible(is_basili)
        self.lbl_sayfa.setVisible(is_basili)
        self.in_sayfa.setVisible(is_basili)

        self.lbl_yol.setVisible(is_ekitap)
        self.in_yol.setVisible(is_ekitap)
        self.btn_dosya.setVisible(is_ekitap)
        self.lbl_format.setVisible(is_ekitap)
        self.in_format.setVisible(is_ekitap)

    def dosya_sec(self):
        yol, _ = QFileDialog.getOpenFileName(self, "Dosya Seç", "", "PDF Dosyaları (*.pdf);;Tüm Dosyalar (*)")
        if yol:
            self.in_yol.setText(yol)

    def kaydet(self):
        kitap = {
            "baslik": self.in_baslik.text().strip(),
            "yazar": self.in_yazar.text().strip(),
            "yayinyili": self.in_yayinyili.text().strip(),
            "yayinci": self.in_yayinci.text().strip(),
            "tur": self.combo_tur.currentText(),
            "raf": self.in_raf.text().strip(),
            "sayfa": self.in_sayfa.text().strip(),
            "dosya_yolu": self.in_yol.text().strip(),
            "format": self.in_format.text().strip()
        }

        if not kitap["baslik"] or not kitap["yazar"] or not kitap["yayinyili"].isdigit():
            QMessageBox.warning(self, "Eksik Bilgi", "Başlık, Yazar ve Yayın Yılı zorunludur ve yıl sayı olmalıdır.")
            return

        self.kitap_eklendi.emit(kitap)
        self.accept()
        

class KitapGuncelleFormu(QDialog):
    kitap_guncellendi = pyqtSignal(dict)

    def __init__(self, parent=None, kitap=None):
        super().__init__(parent)
        self.setWindowTitle("Kitap Güncelle")
        self.kitap = kitap or {}
        layout = QVBoxLayout()
        self.setLayout(layout)
        self.init_ui(layout)
        self.verileri_yukle()

    def init_ui(self, layout):
        # Ortak Bilgiler
        grup_ortak = QGroupBox("Ortak Bilgiler")
        grid_ortak = QGridLayout()
        grup_ortak.setLayout(grid_ortak)

        self.in_baslik = QLineEdit()
        self.in_yazar = QLineEdit()
        self.in_yayinyili = QLineEdit()
        self.in_yayinci = QLineEdit()

        grid_ortak.addWidget(QLabel("Başlık:"), 0, 0)
        grid_ortak.addWidget(self.in_baslik, 0, 1)
        grid_ortak.addWidget(QLabel("Yazar:"), 1, 0)
        grid_ortak.addWidget(self.in_yazar, 1, 1)
        grid_ortak.addWidget(QLabel("Yayın Yılı:"), 2, 0)
        grid_ortak.addWidget(self.in_yayinyili, 2, 1)
        grid_ortak.addWidget(QLabel("Yayıncı:"), 3, 0)
        grid_ortak.addWidget(self.in_yayinci, 3, 1)

        layout.addWidget(grup_ortak)

        # Tür Seçimi
        tur_bar = QHBoxLayout()
        tur_bar.addWidget(QLabel("Tür:"))
        self.combo_tur = QComboBox()
        self.combo_tur.addItems(["Basılı Kitap", "E-Kitap"])
        self.combo_tur.currentIndexChanged.connect(self.tur_degisti)
        tur_bar.addWidget(self.combo_tur)
        layout.addLayout(tur_bar)

        # Türe Özgü Bilgiler
        self.grup_ozel = QGroupBox("Türe Özgü Bilgiler")
        self.grid_ozel = QGridLayout()
        self.grup_ozel.setLayout(self.grid_ozel)
        layout.addWidget(self.grup_ozel)

        self.lbl_raf = QLabel("Raf Konumu:")
        self.in_raf = QLineEdit()
        self.lbl_sayfa = QLabel("Sayfa Sayısı:")
        self.in_sayfa = QLineEdit()

        self.lbl_yol = QLabel("Dosya Yolu:")
        self.in_yol = QLineEdit()
        self.btn_dosya = QPushButton("Dosya Seç")
        self.btn_dosya.clicked.connect(self.dosya_sec)
        self.lbl_format = QLabel("Dosya Formatı:")
        self.in_format = QLineEdit()

        self.grid_ozel.addWidget(self.lbl_raf, 0, 0)
        self.grid_ozel.addWidget(self.in_raf, 0, 1)
        self.grid_ozel.addWidget(self.lbl_sayfa, 1, 0)
        self.grid_ozel.addWidget(self.in_sayfa, 1, 1)
        self.grid_ozel.addWidget(self.lbl_yol, 2, 0)
        self.grid_ozel.addWidget(self.in_yol, 2, 1)
        self.grid_ozel.addWidget(self.btn_dosya, 2, 2)
        self.grid_ozel.addWidget(self.lbl_format, 3, 0)
        self.grid_ozel.addWidget(self.in_format, 3, 1)

        # Kaydet Butonu
        self.btn_kaydet = QPushButton("Güncelle")
        self.btn_kaydet.clicked.connect(self.kaydet)
        layout.addWidget(self.btn_kaydet)

    def verileri_yukle(self):
        self.in_baslik.setText(self.kitap.get("baslik", ""))
        self.in_yazar.setText(self.kitap.get("yazar", ""))
        yayinyili = self.kitap.get("yayinyili")
        self.in_yayinyili.setText(str(yayinyili) if yayinyili is not None else "")
        self.in_yayinci.setText(self.kitap.get("yayinci", ""))
        tur = self.kitap.get("tur", "Basılı Kitap")
        self.combo_tur.setCurrentText(tur)

        self.in_raf.setText(self.kitap.get("raf", ""))
        sayfa = self.kitap.get("sayfa")
        self.in_sayfa.setText(str(sayfa) if sayfa is not None else "")
        self.in_yol.setText(self.kitap.get("dosya_yolu", ""))
        self.in_format.setText(self.kitap.get("format", ""))

        self.tur_degisti(self.combo_tur.currentIndex())

    def tur_degisti(self, index):
        is_basili = index == 0
        is_ekitap = index == 1

        self.lbl_raf.setVisible(is_basili)
        self.in_raf.setVisible(is_basili)
        self.lbl_sayfa.setVisible(is_basili)
        self.in_sayfa.setVisible(is_basili)

        self.lbl_yol.setVisible(is_ekitap)
        self.in_yol.setVisible(is_ekitap)
        self.btn_dosya.setVisible(is_ekitap)
        self.lbl_format.setVisible(is_ekitap)
        self.in_format.setVisible(is_ekitap)

    def dosya_sec(self):
        yol, _ = QFileDialog.getOpenFileName(self, "Dosya Seç", "", "PDF Dosyaları (*.pdf);;Tüm Dosyalar (*)")
        if yol:
            self.in_yol.setText(yol)

    def kaydet(self):
        kitap = {
            "id": self.kitap.get("id"),  # Güncelleme için ID gerekli
            "baslik": self.in_baslik.text().strip(),
            "yazar": self.in_yazar.text().strip(),
            "yayinyili": self.in_yayinyili.text().strip(),
            "yayinci": self.in_yayinci.text().strip(),
            "tur": self.combo_tur.currentText(),
            "raf": self.in_raf.text().strip(),
            "sayfa": self.in_sayfa.text().strip(),
            "dosya_yolu": self.in_yol.text().strip(),
            "format": self.in_format.text().strip()
        }

        if not kitap["baslik"] or not kitap["yazar"] or not kitap["yayinyili"].isdigit():
            QMessageBox.warning(self, "Eksik Bilgi", "Başlık, Yazar ve Yayın Yılı zorunludur ve yıl sayı olmalıdır.")
            return

        self.kitap_guncellendi.emit(kitap)
        self.accept()        
