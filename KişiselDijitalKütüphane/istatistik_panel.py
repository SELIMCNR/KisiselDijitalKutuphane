from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,QComboBox
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from PyQt6.QtWidgets import QFileDialog
import csv
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

class IstatistikPaneli(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("Kitap İstatistikleri")
        self.setMinimumSize(800, 500)
        self.init_ui()

    def init_ui(self):
        layout = QHBoxLayout()
        sol = QVBoxLayout()
        sag = QVBoxLayout()

        # Metinler
        toplam = self.db.toplam_kitap_sayisi()
        turler = self.db.kitap_tur_dagilimi()
        yazar, adet = self.db.en_populer_yazar()
        ort_sayfa = self.db.ortalama_sayfa_sayisi()

        sol.addWidget(QLabel(f"📚 Toplam Kitap: {toplam}"))
        sol.addWidget(QLabel(f"📘 Basılı Kitap: {turler.get('Basili', 0)}"))
        sol.addWidget(QLabel(f"📱 E-Kitap: {turler.get('EKitap', 0)}"))
        sol.addWidget(QLabel(f"👤 En Popüler Yazar: {yazar} ({adet})"))
        sol.addWidget(QLabel(f"📄 Ortalama Sayfa: {ort_sayfa}"))

        # Grafik
        yillar = self.db.yillara_gore_dagilim()
        fig = Figure(figsize=(5, 3))
        canvas = FigureCanvas(fig)
        ax = fig.add_subplot(111)
        ax.bar([str(y[0]) for y in yillar], [y[1] for y in yillar], color="teal")
        ax.set_title("Yıllara Göre Kitap Dağılımı")
        ax.set_xlabel("Yıl")
        ax.set_ylabel("Kitap Sayısı")
        fig.tight_layout()

        sag.addWidget(canvas)
       
        layout.addLayout(sol)
        layout.addLayout(sag)
        self.setLayout(layout)
        from PyQt6.QtWidgets import QDateEdit
        from datetime import datetime
        self.combo_grafik = QComboBox()
        self.combo_grafik.addItems(["Bar", "Pasta"])
        self.combo_grafik.currentIndexChanged.connect(self.grafik_guncelle)
        self.baslangic_yil = QDateEdit()
        self.bitis_yil = QDateEdit()
        self.baslangic_yil.setDisplayFormat("yyyy")
        self.bitis_yil.setDisplayFormat("yyyy")
        self.baslangic_yil.setDate(datetime(2000, 1, 1))
        self.bitis_yil.setDate(datetime.now())

        filtre_btn = QPushButton("Filtrele")
        filtre_btn.clicked.connect(self.grafik_guncelle)
        sol.addWidget(QLabel("Grafik Türü:"))
        sol.addWidget(self.combo_grafik)
        sol.addWidget(QLabel("Yıl Aralığı:"))
        sol.addWidget(self.baslangic_yil)
        sol.addWidget(self.bitis_yil)
        sol.addWidget(filtre_btn)
       
        btn_pdf = QPushButton("PDF Olarak Kaydet")
        btn_pdf.clicked.connect(self.pdf_aktar)
        sol.addWidget(btn_pdf)
        btn_csv = QPushButton("CSV Olarak Kaydet")
        btn_csv.clicked.connect(self.csv_aktar)
        sol.addWidget(btn_csv)
    def pdf_aktar(self):
        dosya_yolu, _ = QFileDialog.getSaveFileName(self, "PDF olarak kaydet", "", "PDF Files (*.pdf)")
        if not dosya_yolu:
            return

        c = canvas.Canvas(dosya_yolu, pagesize=A4)
        c.setFont("Helvetica", 12)
        c.drawString(50, 800, "📊 Kitap İstatistikleri")

        y = 760
        c.drawString(50, y, f"Toplam Kitap: {self.db.toplam_kitap_sayisi()}")
        y -= 20
        c.drawString(50, y, f"Basılı Kitap: {self.db.kitap_tur_dagilimi().get('Basili', 0)}")
        y -= 20
        c.drawString(50, y, f"E-Kitap: {self.db.kitap_tur_dagilimi().get('EKitap', 0)}")
        y -= 20
        yazar, adet = self.db.en_populer_yazar()
        c.drawString(50, y, f"En Popüler Yazar: {yazar} ({adet})")
        y -= 20
        c.drawString(50, y, f"Ortalama Sayfa: {self.db.ortalama_sayfa_sayisi()}")

        c.save()    
    def grafik_guncelle(self):
        fig = Figure(figsize=(5, 3))
        self.canvas = FigureCanvas(fig)

        # Örnek veri (gerçek sistemde veritabanından gelir)
        filtreli = [(2020, 5), (2021, 8), (2022, 3)]

        # Grafik türü seçimi
        grafik_turu = self.combo_grafik.currentText() if hasattr(self, "combo_grafik") else "Bar"

        # Grafik alanını temizle
        self.canvas.figure.clear()
        ax = self.canvas.figure.add_subplot(111)

        # Veri ayrıştırma
        x = [str(y[0]) for y in filtreli]
        y = [y[1] for y in filtreli]

        # Grafik çizimi
        if grafik_turu == "Bar":
            ax.bar(x, y, color="teal")
            ax.set_title("Yıllara Göre Kitap Dağılımı")
            ax.set_xlabel("Yıl")
            ax.set_ylabel("Kitap Sayısı")
        else:
            ax.pie(y, labels=x, autopct="%1.1f%%")
            ax.set_title("Yıllara Göre Kitap Dağılımı (Pasta Grafik)")

        self.canvas.draw()
    import csv

    def csv_aktar(self):
        dosya_yolu, _ = QFileDialog.getSaveFileName(self, "CSV olarak kaydet", "", "CSV Files (*.csv)")
        if not dosya_yolu:
            return

        yillar = self.db.yillara_gore_dagilim()
        with open(dosya_yolu, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Yıl", "Kitap Sayısı"])
            writer.writerows(yillar)        