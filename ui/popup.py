from PySide6.QtCore import Qt
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout


class SuggestionPopup(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowFlags(
            Qt.WindowType.Tool
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.setObjectName("suggestionPopup")
        self.setStyleSheet("""
            QWidget#suggestionPopup {
                background: #202124;
                border: 1px solid #555;
                border-radius: 12px;
            }
            QLabel {
                color: #f1f3f4;
                background: transparent;
                border: none;
                font-size: 14px;
            }
            QLabel#heading {
                color: #8ab4f8;
                font-weight: bold;
            }
        """)

        self.setFixedWidth(360)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)

        heading = QLabel("WriteMate · Suggestion")
        heading.setObjectName("heading")

        self.text = QLabel()
        self.text.setWordWrap(True)
        self.text.setTextFormat(Qt.TextFormat.PlainText)

        layout.addWidget(heading)
        layout.addWidget(self.text)
        self.hide()

    def show_suggestion(self, text):
        self.text.setText(text)
        self.adjustSize()

        pos = QCursor.pos()
        screen = QApplication.screenAt(pos) or QApplication.primaryScreen()
        area = screen.availableGeometry()

        x = min(pos.x() + 16, area.right() - self.width() + 1)
        y = min(pos.y() + 20, area.bottom() - self.height() + 1)

        self.move(max(area.left(), x), max(area.top(), y))
        self.show()