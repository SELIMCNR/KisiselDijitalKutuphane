# 📚 Kişisel Dijital Kütüphane

Kullanıcı dostu, güvenli ve modüler bir kitap yönetim sistemi. PyQt6 ile geliştirilen bu masaüstü uygulama; kitap ekleme, filtreleme, istatistiksel analiz, PDF çıktısı ve rol tabanlı erişim gibi özelliklerle donatılmıştır.

## 🚀 Özellikler

### 🔍 Gelişmiş Filtreleme
- Yazar, tür, yıl aralığına göre filtreleme
- Aç/kapa panel kontrolü ile sade arayüz
- Dinamik tablo güncelleme

### 📊 İstatistik Paneli
- Toplam kitap, tür dağılımı, en popüler yazar
- Yıllara göre grafik (bar/pasta)
- Tarih aralığı filtresi
- PDF ve CSV dışa aktarma

### 🧾 PDF Kitap Listesi Çıktısı
- Tüm veya filtrelenmiş kitapları PDF olarak kaydetme
- Sayfa başına otomatik geçiş
- Başlık, yazar, yıl bilgileriyle düzenli çıktı

### 🔐 Rol Tabanlı Yetkilendirme
- Admin yetkisiyle kitap silme/güncelleme erişimi
- Kullanıcı rolüne göre buton aktifliği

### 📦 Modüler Kod Yapısı
- `controller.py`, `view.py`, `db_manager.py` şeklinde ayrılmış
- Her modül sürdürülebilir ve genişletilebilir

## 🛠️ Kurulum

```bash
pip install PyQt6 matplotlib reportlab
