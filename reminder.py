import sys
import random
import time
from pathlib import Path
from PyQt6.QtWidgets import QApplication, QWidget, QLabel
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QPainter, QColor, QPen

# ============================================================
# CONFIG
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
QUOTE_FILE = BASE_DIR / "quotes.txt"

INTERVAL = 1800       # seconds between popups (30 mins)
DISPLAY_TIME = 10000  # ms the popup stays visible (10 sec)

POPUP_W = 1500
POPUP_H = 650

# ============================================================
# QUOTES LOADER
# ============================================================

def load_quotes():
    path = Path(QUOTE_FILE)
    if not path.exists():
        return ["quotes.txt missing"]
    with open(path, "r", encoding="utf-8") as f:
        quotes = [line.strip() for line in f if line.strip()]
    return quotes if quotes else ["No quotes found"]

# ============================================================
# OVERLAY — fullscreen black dim behind the popup
# ============================================================

class Overlay(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |     # no title bar
            Qt.WindowType.WindowStaysOnTopHint |    # always on top
            Qt.WindowType.Tool                      # no taskbar entry
        )

        # needed for the background alpha to actually work on wayland
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # stretch to fill entire primary screen
        screen = QApplication.primaryScreen().geometry()
        self.setGeometry(screen)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # QColor(R, G, B, A) — A is 0-255, so 200 ≈ 78% opacity black
        painter.fillRect(self.rect(), QColor(0, 0, 0, 200))

        painter.end()

# ============================================================
# POPUP — the actual break reminder card
# ============================================================

class PopupWindow(QWidget):
    def __init__(self, quote: str):
        super().__init__()

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )

        # transparent bg so paintEvent handles all drawing
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self.setFixedSize(POPUP_W, POPUP_H)

        # center on screen
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - POPUP_W) // 2
        y = (screen.height() - POPUP_H) // 2
        self.move(x, y)

        self.quote = quote

        # --- HEADER LABEL ---
        self.header_label = QLabel("BREAK REMINDER", self)
        self.header_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.header_label.setFont(QFont("JetBrains Mono", 22, QFont.Weight.Bold))
        self.header_label.setStyleSheet("color: #ff5555; background: transparent;")
        self.header_label.setGeometry(POPUP_W // 2 - 250, 45, 500, 60)

        # --- QUOTE LABEL ---
        # sits in the vertical center of the card
        self.quote_label = QLabel(quote, self)
        self.quote_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.quote_label.setWordWrap(True)
        self.quote_label.setFont(QFont("JetBrains Mono", 28, QFont.Weight.Bold))
        self.quote_label.setStyleSheet("color: #00ff88; background: transparent;")
        self.quote_label.setGeometry(200, 200, 1100, 250)

        # --- FOOTER LABEL ---
        self.footer_label = QLabel("SYSTEM NOTICE : USER REQUIRES RECOVERY PERIOD", self)
        self.footer_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.footer_label.setFont(QFont("JetBrains Mono", 14))
        self.footer_label.setStyleSheet("color: #00aa55; background: transparent;")
        self.footer_label.setGeometry(200, 580, 1100, 40)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        W, H = self.width(), self.height()

        # --- CARD BACKGROUND ---
        painter.fillRect(self.rect(), QColor(4, 27, 4))  # dark green-black

        # --- CRT SCANLINES ---
        # thin horizontal lines every 5px for that terminal monitor effect
        pen = QPen(QColor(10, 45, 10))
        pen.setWidth(1)
        painter.setPen(pen)
        for y in range(0, H, 5):
            painter.drawLine(0, y, W, y)

        # --- OUTER BORDER ---
        pen.setColor(QColor(0, 170, 68))   # bright green
        pen.setWidth(3)
        painter.setPen(pen)
        painter.drawRect(10, 10, W - 20, H - 20)

        # --- INNER BORDER ---
        pen.setColor(QColor(0, 51, 17))    # dim green
        pen.setWidth(2)
        painter.setPen(pen)
        painter.drawRect(20, 20, W - 40, H - 40)

        # --- HEADER BOX (red bg behind "BREAK REMINDER") ---
        painter.fillRect(W // 2 - 200, 40, 400, 70, QColor(42, 0, 0))  # dark red fill
        pen.setColor(QColor(255, 51, 51))  # red border
        pen.setWidth(2)
        painter.setPen(pen)
        painter.drawRect(W // 2 - 200, 40, 400, 70)

        painter.end()

# ============================================================
# SHOW POPUP — creates app instance, runs event loop once
# ============================================================

def show_popup(quote: str):
    # reuse existing QApplication if somehow already alive, else create fresh
    app = QApplication.instance() or QApplication(sys.argv)

    # draw overlay first so it's behind the popup
    overlay = Overlay()
    overlay.show()

    popup = PopupWindow(quote)
    popup.show()
    popup.raise_()           # bring to front
    popup.activateWindow()   # steal focus so it's not ignored

    def close_all():
        overlay.close()
        popup.close()
        app.quit()  # exits the event loop so time.sleep can resume

    # auto-close after DISPLAY_TIME ms
    QTimer.singleShot(DISPLAY_TIME, close_all)

    app.exec()  # blocks here until close_all() calls app.quit()

# ============================================================
# MAIN LOOP
# ============================================================

def main():
    quotes = load_quotes()
    while True:
        quote = random.choice(quotes)
        show_popup(quote)
        time.sleep(INTERVAL)  # chill for 30 mins, then repeat

if __name__ == "__main__":
    main()