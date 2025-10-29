import json, os
from datetime import datetime, timedelta

ENGEL_DOSYASI = "engel.json"
ENGEL_SURESI = timedelta(minutes=5)
DENEME_SINIRI = 5

def engel_durumu(kullanici):
    if not os.path.exists(ENGEL_DOSYASI):
        return False

    try:
        with open(ENGEL_DOSYASI, "r", encoding="utf-8") as f:
            veriler = json.load(f)
    except Exception as e:
        print(f"Engel dosyası okunamadı: {e}")
        return False

    kayit = veriler.get(kullanici)
    if not kayit or "zaman" not in kayit:
        return False

    try:
        engel_zamani = datetime.fromisoformat(kayit["zaman"])
    except ValueError:
        return False

    if datetime.now() < engel_zamani + ENGEL_SURESI:
        return True
    else:
        # Engel süresi dolduysa kaldır
        veriler.pop(kullanici, None)
        try:
            with open(ENGEL_DOSYASI, "w", encoding="utf-8") as f:
                json.dump(veriler, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Engel dosyası yazılamadı: {e}")
        return False

def engel_arttir(kullanici):
    veriler = {}

    if os.path.exists(ENGEL_DOSYASI):
        try:
            with open(ENGEL_DOSYASI, "r", encoding="utf-8") as f:
                veriler = json.load(f)
        except Exception as e:
            print(f"Engel dosyası okunamadı: {e}")

    kayit = veriler.get(kullanici, {"sayac": 0, "zaman": None})
    kayit["sayac"] += 1

    if kayit["sayac"] >= DENEME_SINIRI:
        kayit["zaman"] = datetime.now().isoformat()
        kayit["sayac"] = 0  # Sayacı sıfırla ve engeli başlat

    veriler[kullanici] = kayit

    try:
        with open(ENGEL_DOSYASI, "w", encoding="utf-8") as f:
            json.dump(veriler, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Engel dosyası yazılamadı: {e}")