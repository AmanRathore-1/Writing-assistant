
import sys

from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QVBoxLayout,
    QTextEdit,
    QPushButton
)

from PySide6.QtCore import Qt
from ai_engine import improve_text


class WriteMate(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("WriteMate AI")
        self.setFixedSize(400, 390)

        self.setWindowFlags(
            Qt.WindowType.WindowStaysOnTopHint
        )

        layout = QVBoxLayout()

        title = QLabel("WriteMate AI ✨")
        title.setStyleSheet(
            "font-size: 24px; font-weight: bold;"
        )

        subtitle = QLabel("Your personal AI writing assistant")

        self.text_input = QTextEdit()
        self.text_input.setPlaceholderText(
            "Enter your sentence here..."
        )

        self.suggest_button = QPushButton("Improve Writing")

        self.result = QLabel("Your AI suggestion will appear here.")
        self.result.setWordWrap(True)

        self.copy_button = QPushButton("Copy Suggestion")
        self.copy_button.setEnabled(False)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(self.text_input)
        layout.addWidget(self.suggest_button)
        layout.addWidget(self.result)
        layout.addWidget(self.copy_button)

        self.setLayout(layout)

        self.suggest_button.clicked.connect(
            self.generate_suggestion
        )

        self.copy_button.clicked.connect(
            self.copy_suggestion
        )

        self.current_suggestion = ""

    def generate_suggestion(self):

        original_text = self.text_input.toPlainText().strip()

        if not original_text:
            self.result.setText("Please enter some text first.")
            return

        self.suggest_button.setEnabled(False)
        self.copy_button.setEnabled(False)

        self.suggest_button.setText("Thinking...")
        self.result.setText("AI is improving your writing...")

        QApplication.processEvents()

        suggestion = improve_text(original_text)

        self.current_suggestion = suggestion

        self.result.setText(
            "AI Suggestion:\n\n" + suggestion
        )

        if not suggestion.startswith("Error:"):
            self.copy_button.setEnabled(True)

        self.suggest_button.setEnabled(True)
        self.suggest_button.setText("Improve Writing")

    def copy_suggestion(self):

        if self.current_suggestion:
            QApplication.clipboard().setText(
                self.current_suggestion
            )

            self.copy_button.setText("Copied!")

            self.result.setText(
                "Suggestion copied successfully!"
            )


app = QApplication(sys.argv)

window = WriteMate()
window.show()

sys.exit(app.exec())
