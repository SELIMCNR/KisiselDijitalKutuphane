import json, os
from datetime import datetime, timedelta
def oturumu_kaydet(kullanici):
    with open("oturum.json", "w", encoding="utf-8") as f:
        json.dump({"kullanici": kullanici}, f, ensure_ascii=False, indent=2)
def oturumu_yukle():
    if os.path.exists("oturum.json"):
        with open("oturum.json", "r", encoding="utf-8") as f:
            return json.load(f).get("kullanici")
    return None

def oturumu_temizle():
    if os.path.exists("oturum.json"):
        os.remove("oturum.json")

def giris_logla(kullanici, basarili=True):
    zaman = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    durum = "BAŞARILI" if basarili else "BAŞARISIZ"
    with open("giris_loglari.txt", "a", encoding="utf-8") as f:
        f.write(f"[{zaman}] {kullanici} → {durum}\n")