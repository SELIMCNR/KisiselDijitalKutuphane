import sys
from PyQt6.QtWidgets import QDialog, QMessageBox
from model import KutuphaneDB, BasiliKitap, EKitap
from view import GirisFormu, MainWindow, KitapEkleFormu, KitapGuncelleFormu
from utils import oturumu_yukle, oturumu_temizle, giris_logla,oturumu_kaydet

class KutuphaneController:
    def __init__(self):
        self.db_manager = KutuphaneDB()
        self.db_manager.kullanici_ekle("admin", "1234_admin_1907", "admin")

        kayitli_kullanici = oturumu_yukle()
        if kayitli_kullanici:
            rol = self.db_manager.giris_kontrol(kayitli_kullanici, bypass=True)
            if rol:
                self.baslat(rol)
                return

        self.giris_formu = GirisFormu(self.db_manager)
        self.giris_formu.giris_yapildi.connect(self.baslat)
        sonuc = self.giris_formu.exec()
        if sonuc != QDialog.DialogCode.Accepted:
            sys.exit()

    def baslat(self, rol):
        self.kullanici_rolu = rol
        self.ana_pencere = MainWindow(self.db_manager, self, rol=rol)
        self.ana_pencere.show()
        self.listeyi_guncelle()

    def listeyi_guncelle(self):
        kitaplar = self.db_manager.tum_kitaplari_cek()
        self.ana_pencere.tabloyu_doldur(kitaplar)
    def kitap_ara(self, terim: str):
        try:
            kitaplar = self.db_manager.kitap_ara(terim)
            self.ana_pencere.tabloyu_doldur(kitaplar)
        except Exception as e:
             QMessageBox.critical(self.ana_pencere, "Arama Hatası", str(e))
    def kitap_ekle_diyalogunu_goster(self):
        self.ekle_diyalog = KitapEkleFormu(self.ana_pencere)
        self.ekle_diyalog.kitap_eklendi.connect(self.kitap_ekle_iste)
        self.ekle_diyalog.exec()

    def kitap_ekle_iste(self, data: dict):
        try:
            baslik = data.get('baslik', '').strip()
            yazar = data.get('yazar', '').strip()
            yayinyili = data.get('yayinyili', '').strip()
            yayinci = data.get('yayinci', '').strip() or None
            tur = data.get('tur', 'Basılı Kitap')

            if not baslik or not yazar or not yayinyili.isdigit():
                QMessageBox.warning(self.ana_pencere, "Hata", "Başlık, Yazar ve Yayın Yılı zorunludur.")
                return

            if tur == "Basılı Kitap":
                kitap = BasiliKitap(baslik, yazar, yayinyili, data.get('raf'), data.get('sayfa'), yayinci)
            else:
                kitap = EKitap(baslik, yazar, yayinyili, data.get('dosya_yolu'), data.get('format'), yayinci)

            if self.db_manager.kitap_ekle(kitap):
                QMessageBox.information(self.ana_pencere, "Başarılı", f"{kitap.baslik} eklendi.")
                self.listeyi_guncelle()
            else:
                QMessageBox.critical(self.ana_pencere, "Hata", "Veritabanı hatası.")
        except Exception as e:
            QMessageBox.critical(self.ana_pencere, "Kritik Hata", str(e))
    def toggle_filtre_paneli(self):
        durum = self.btn_filtre_toggle.isChecked()
        self.filtre_paneli.setVisible(durum)
        self.btn_filtre_toggle.setText("🔍 Filtreyi Gizle" if durum else "🔍 Filtreyi Göster")        
    def kitap_sil(self, kitap_id):
        if self.db_manager.kitap_sil(kitap_id):
            QMessageBox.information(self.ana_pencere, "Başarılı", "Kitap silindi.")
            self.listeyi_guncelle()
        else:
            QMessageBox.critical(self.ana_pencere, "Hata", "Silme işlemi başarısız.")
    def kitap_guncelle_diyalog(self, kitap_id):
        
        kitap = self.db_manager.kitap_getir(kitap_id)
        if not kitap:
            QMessageBox.warning(self.ana_pencere, "Hata", "Kitap bulunamadı.")
            return

        self.guncelle_diyalog = KitapGuncelleFormu(self.ana_pencere, kitap)
        self.guncelle_diyalog.kitap_guncellendi.connect(self.kitap_guncelle_iste)
        self.guncelle_diyalog.exec()

    def kitap_guncelle_iste(self, kitap: dict):
        try:
            if self.db_manager.kitap_guncelle(kitap):
                QMessageBox.information(self.ana_pencere, "Başarılı", "Kitap güncellendi.")
                self.listeyi_guncelle()
            else:
                QMessageBox.critical(self.ana_pencere, "Hata", "Güncelleme başarısız.")
        except Exception as e:
            QMessageBox.critical(self.ana_pencere, "Kritik Hata", str(e))

    def __del__(self):
        oturumu_temizle()