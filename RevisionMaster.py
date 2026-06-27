import sys
import json
import random
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

SAVE_FILE = "flashcards.json"

class Flashcard:
    def __init__(self, question, answer):
        self.question = question
        self.answer = answer

    def to_dict(self):
        return {"question": self.question, "answer": self.answer}

    @staticmethod
    def from_dict(data):
        return Flashcard(data["question"], data["answer"])


class FlashcardPopup(QDialog):
    def __init__(self, card, on_next_callback, saved_geometry=None, parent=None):
        super().__init__(parent)
        self.card = card
        self.on_next_callback = on_next_callback
        self.showing_answer = False

        # Frameless tool window (removes taskbar icon, stays on top)
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setMouseTracking(True)
        
        # Ultra-compact constraints
        self.setMinimumSize(280, 150)
        
        # Geometry persistence handling
        if saved_geometry:
            self.setGeometry(saved_geometry)
        else:
            self.resize(340, 180)
            self.center_on_screen()

        self._drag_position = None
        self._resize_margin = 12
        self._is_resizing = False

        self.init_ui()

    def init_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        self.container = QFrame()
        self.container.setObjectName("popupContainer")
        outer.addWidget(self.container)

        # Compact card styling with enhanced typography contrast
        self.container.setStyleSheet("""
            #popupContainer {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #090d16, stop:1 #020617);
                border: 2px solid #6366f1;
                border-radius: 12px;
            }
            QLineEdit {
                background: #1e293b;
                color: #ffffff;
                border: 1px solid #475569;
                border-radius: 6px;
                padding: 4px 8px;
                font-family: 'Segoe UI';
                font-size: 13px;
            }
            QPushButton {
                background: #4f46e5;
                color: white;
                font-weight: 700;
                border-radius: 6px;
                padding: 4px 12px;
                font-family: 'Segoe UI';
                font-size: 12px;
            }
            QPushButton:hover { background: #6366f1; }
        """)

        layout = QVBoxLayout(self.container)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(8)

        # Header bar
        header = QHBoxLayout()
        title_lbl = QLabel("🧠 QUICK REVISION")
        title_lbl.setStyleSheet("font-size: 10px; color: #818cf8; font-weight: 800; letter-spacing: 1px;")
        close_btn = QPushButton("×")
        close_btn.setFixedSize(18, 18)
        close_btn.setStyleSheet("background: transparent; color: #64748b; font-size: 14px; padding:0; border: none;")
        close_btn.clicked.connect(self.close)
        header.addWidget(title_lbl)
        header.addStretch()
        header.addWidget(close_btn)
        layout.addLayout(header)

        # Formula Display Area (Highly optimized for readability)
        self.q_label = QLabel(self.card.question)
        self.q_label.setWordWrap(True)
        self.q_label.setAlignment(Qt.AlignCenter)
        self.q_label.setStyleSheet("""
            color: #f3f4f6; 
            font-family: 'Consolas', 'Courier New', monospace; 
            font-size: 16px; 
            font-weight: 700;
            background: rgba(99, 102, 241, 0.08);
            border-radius: 6px;
            padding: 8px;
        """)
        layout.addWidget(self.q_label, 1)

        # Input field
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Type answer...")
        self.input_field.returnPressed.connect(self.handle_action)
        layout.addWidget(self.input_field)

        # Result display
        self.ans_label = QLabel("")
        self.ans_label.setWordWrap(True)
        self.ans_label.setAlignment(Qt.AlignCenter)
        self.ans_label.setStyleSheet("font-size: 13px; font-weight: 700; font-family: 'Segoe UI';")
        layout.addWidget(self.ans_label)

        # Actions layout
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self.action_btn = QPushButton("Show Answer")
        self.action_btn.clicked.connect(self.handle_action)
        btn_layout.addWidget(self.action_btn)
        layout.addLayout(btn_layout)

    def center_on_screen(self):
        screen = QApplication.primaryScreen().geometry()
        self.move((screen.width() - self.width()) // 2, (screen.height() - self.height()) // 2)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            rect = self.rect()
            # Corner sizing boundary logic
            if event.x() >= rect.width() - self._resize_margin and event.y() >= rect.height() - self._resize_margin:
                self._is_resizing = True
            else:
                self._is_resizing = False
                self._drag_position = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        rect = self.rect()
        if event.x() >= rect.width() - self._resize_margin and event.y() >= rect.height() - self._resize_margin:
            self.setCursor(Qt.SizeFDiagCursor)
        else:
            self.setCursor(Qt.ArrowCursor)

        if event.buttons() == Qt.LeftButton:
            if self._is_resizing:
                new_width = max(self.minimumWidth(), event.x())
                new_height = max(self.minimumHeight(), event.y())
                self.resize(new_width, new_height)
            elif self._drag_position is not None:
                self.move(event.globalPos() - self._drag_position)
            event.accept()

    def mouseReleaseEvent(self, event):
        self._is_resizing = False
        event.accept()

    def handle_action(self):
        if not self.showing_answer:
            user_ans = self.input_field.text().strip().lower()
            correct_ans = self.card.answer.strip().lower()

            if user_ans == correct_ans:
                self.ans_label.setText(f"🎉 Correct! {self.card.answer}")
                self.ans_label.setStyleSheet("color: #10b981; font-size: 13px; font-weight: 700;")
            else:
                self.ans_label.setText(f"💡 Answer: {self.card.answer}")
                self.ans_label.setStyleSheet("color: #f59e0b; font-size: 13px; font-weight: 700;")

            self.action_btn.setText("Next")
            self.showing_answer = True
        else:
            # Capture final dimensions right before closing down to pass to parent app instance
            if self.parent():
                self.parent().popup_geometry = self.geometry()
            self.close()
            self.on_next_callback()


class FlashcardApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Formula Loop Manager")
        self.resize(650, 450)

        self.cards = []
        self.interval_minutes = 15
        self.active_popup = None
        self.popup_geometry = None  # Global position tracker variable

        self.init_ui()
        self.init_tray()
        self.load_cards()

        self.loop_timer = QTimer(self)
        self.loop_timer.timeout.connect(self.trigger_popup)
        self.loop_timer.start(self.interval_minutes * 60 * 1000)

        self.show()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(15, 15, 15, 15)

        self.setStyleSheet("""
            QMainWindow { background-color: #0f172a; }
            QLabel { color: #e2e8f0; font-family: 'Segoe UI'; font-size: 14px; }
            QLineEdit { background-color: #1e293b; color: white; border: 1px solid #334155; border-radius: 6px; padding: 6px; }
            QListWidget { background-color: #1e293b; color: white; border: 1px solid #334155; border-radius: 8px; padding: 5px; }
            QPushButton { background-color: #4f46e5; color: white; border: none; border-radius: 6px; padding: 7px 14px; font-weight: bold; }
            QPushButton:hover { background-color: #6366f1; }
            QSpinBox { background-color: #1e293b; color: white; border: 1px solid #334155; padding: 4px; border-radius: 6px; }
        """)

        config_layout = QHBoxLayout()
        config_layout.addWidget(QLabel("Display Interval (Minutes):"))
        self.time_box = QSpinBox()
        self.time_box.setRange(1, 1440)
        self.time_box.setValue(self.interval_minutes)
        self.time_box.valueChanged.connect(self.update_interval)
        config_layout.addWidget(self.time_box)
        
        test_btn = QPushButton("⚡ Test Popup Now")
        test_btn.setStyleSheet("background-color: #059669;")
        test_btn.clicked.connect(self.trigger_popup)
        config_layout.addWidget(test_btn)
        config_layout.addStretch()
        main_layout.addLayout(config_layout)

        main_layout.addWidget(QLabel("Formula Bank / Flashcards Editor:"))

        input_layout = QHBoxLayout()
        self.q_input = QLineEdit()
        self.q_input.setPlaceholderText("Formula prompt (e.g., d/dx sin(x))")
        self.ans_input = QLineEdit()
        self.ans_input.setPlaceholderText("Answer (e.g., cos(x))")
        add_btn = QPushButton("➕ Add Item")
        add_btn.clicked.connect(self.add_item)
        
        input_layout.addWidget(self.q_input, 3)
        input_layout.addWidget(self.ans_input, 2)
        input_layout.addWidget(add_btn, 1)
        main_layout.addLayout(input_layout)

        self.list_widget = QListWidget()
        main_layout.addWidget(self.list_widget)

        actions_layout = QHBoxLayout()
        del_btn = QPushButton("🗑 Delete Selected")
        del_btn.setStyleSheet("background-color: #dc2626;")
        del_btn.clicked.connect(self.delete_item)
        actions_layout.addWidget(del_btn)
        actions_layout.addStretch()
        main_layout.addLayout(actions_layout)

    def init_tray(self):
        icon = self.style().standardIcon(QStyle.SP_ComputerIcon)
        self.tray = QSystemTrayIcon(icon, self)
        self.tray.setToolTip("Formula Loop Application")

        menu = QMenu()
        show_action = menu.addAction("Open Dashboard")
        show_action.triggered.connect(self.show_dashboard)
        
        popup_action = menu.addAction("Force Popup Prompt")
        popup_action.triggered.connect(self.trigger_popup)
        
        menu.addSeparator()
        quit_action = menu.addAction("Exit App Completely")
        quit_action.triggered.connect(QApplication.quit)

        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self.on_tray_activated)
        self.tray.show()

    def on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.Trigger:
            if self.isVisible():
                self.hide()
            else:
                self.show_dashboard()

    def show_dashboard(self):
        self.show()
        self.raise_()
        self.activateWindow()

    def closeEvent(self, event):
        event.ignore()
        self.hide()
        self.tray.showMessage("Formula Loop Running", "The app is active from your system tray.", QSystemTrayIcon.Information, 2000)

    def update_interval(self, value):
        self.interval_minutes = value
        self.loop_timer.stop()
        self.loop_timer.start(self.interval_minutes * 60 * 1000)

    def add_item(self):
        q = self.q_input.text().strip()
        a = self.ans_input.text().strip()
        if q and a:
            card = Flashcard(q, a)
            self.cards.append(card)
            self.refresh_list()
            self.save_cards()
            self.q_input.clear()
            self.ans_input.clear()

    def delete_item(self):
        row = self.list_widget.currentRow()
        if row >= 0:
            self.cards.pop(row)
            self.refresh_list()
            self.save_cards()

    def refresh_list(self):
        self.list_widget.clear()
        for c in self.cards:
            self.list_widget.addItem(f"Prompt: {c.question}  ➔  Ans: {c.answer}")

    def trigger_popup(self):
        if not self.cards:
            return
            
        # Catch if a user resized or repositioned an active window block right before triggering a clean one
        if self.active_popup and self.active_popup.isVisible():
            self.popup_geometry = self.active_popup.geometry()
            self.active_popup.close()

        selected_card = random.choice(self.cards)
        
        # Instantiate with parent scope reference self to access 'self.popup_geometry' memory seamlessly
        self.active_popup = FlashcardPopup(selected_card, self.trigger_popup, self.popup_geometry, self)
        self.active_popup.show()

    def save_cards(self):
        with open(SAVE_FILE, "w") as f:
            json.dump([c.to_dict() for c in self.cards], f, indent=4)

    def load_cards(self):
        try:
            with open(SAVE_FILE, "r") as f:
                self.cards = [Flashcard.from_dict(d) for d in json.load(f)]
            self.refresh_list()
        except Exception:
            self.cards = [
                Flashcard("Derivative of ln(x)", "1/x"),
                Flashcard("Euler's Identity formula: e^(i*pi) + 1 =", "0")
            ]
            self.refresh_list()
            self.save_cards()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    win = FlashcardApp()
    sys.exit(app.exec_())