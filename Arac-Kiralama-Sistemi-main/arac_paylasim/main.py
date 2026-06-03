# ============================================================
#   main.py — Genel Login + Admin/Müşteri Yönlendirme
#
#   Bu dosya çalıştırıldığında genel login açılır.
#   Admin → AdminPanel,  Müşteri → CustomerPanel (masaüstü)
#   Yönlendirme ui/login.py içinde yapılır.
# ============================================================

import sys
from PyQt6.QtCore import Qt, QCoreApplication

# QtWebEngine için OpenGL context paylaşımı QApplication'dan ÖNCE set edilmeli.
QCoreApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
# Kuruluysa QtWebEngine'i eager import et — initialization order'ı garanti eder.
try:
    from PyQt6 import QtWebEngineWidgets  # noqa: F401  # pyright: ignore[reportUnusedImport]
    _ = QtWebEngineWidgets  # side-effect: OpenGL/WebEngine init sırasını sabitler
except ImportError:
    pass

from PyQt6.QtWidgets import QApplication
from backend         import Backend
from ui.login        import LoginScreen


def main():
    app = QApplication(sys.argv)
    backend = Backend()
    login = LoginScreen(backend)
    login.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
