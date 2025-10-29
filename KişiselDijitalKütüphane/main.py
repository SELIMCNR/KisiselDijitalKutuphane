import sys
from PyQt6.QtWidgets import QApplication
from controller import KutuphaneController

def main():
    app = QApplication(sys.argv)

    try:
        controller = KutuphaneController()
        exit_code = app.exec()
    except Exception as e:
        print(f"Uygulama başlatılırken hata oluştu: {e}")
        exit_code = 1

    sys.exit(exit_code)

if __name__ == "__main__":
    main()