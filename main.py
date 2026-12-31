import sys
import ctypes

from PySide6.QtCore import QThread, Signal, QTimer
from PySide6.QtWidgets import QApplication

from core.text_monitor import TextMonitor
from core.text_replacer import replace_text
from ai_engine import improve_text
from ui.popup import SuggestionPopup


class AIWorker(QThread):
    result = Signal(str)

    def __init__(self, text):
        super().__init__()
        self.text = text

    def run(self):
        self.result.emit(improve_text(self.text))


class WriteMate:

    def __init__(self):
        self.popup = SuggestionPopup()

        self.worker = None
        self.latest = ""
        self.processing = ""
        self.correction = ""
        self.supported = False
        self.pending = False
        self.hotkey_pressed = False

        self.monitor = TextMonitor()
        self.monitor.status.connect(self.on_status)
        self.monitor.detected.connect(self.on_text)
        self.monitor.start()

        self.timer = QTimer()
        self.timer.timeout.connect(self.check_hotkey)
        self.timer.start(50)

    def on_status(self, status):
        self.supported = status.startswith(
            "Notepad detected"
        )

        if not self.supported:
            self.latest = ""
            self.correction = ""
            self.pending = False
            self.popup.hide()

    def on_text(self, text):
        self.latest = text
        self.correction = ""
        self.pending = True
        self.popup.hide()

        if self.worker is None:
            self.generate()

    def generate(self):
        if not self.supported or not self.latest:
            return

        self.pending = False
        self.processing = self.latest

        self.worker = AIWorker(self.processing)
        self.worker.result.connect(self.on_result)
        self.worker.finished.connect(self.on_finished)
        self.worker.start()

    def on_result(self, result):
        if not self.supported:
            return

        if self.processing != self.latest:
            return

        if result.startswith("Error:"):
            print(result)
            return

        if result.strip() == self.processing.strip():
            return

        self.correction = result.strip()
        self.popup.show_suggestion(self.correction)

    def on_finished(self):
        self.worker.deleteLater()
        self.worker = None

        if self.pending:
            self.generate()

    def check_hotkey(self):
        user32 = ctypes.windll.user32

        ctrl = bool(user32.GetAsyncKeyState(0x11) & 0x8000)
        space = bool(user32.GetAsyncKeyState(0x20) & 0x8000)

        pressed = ctrl and space

        if pressed:
            self.hotkey_pressed = True

        elif self.hotkey_pressed:
            if ctrl or space:
                return

            self.hotkey_pressed = False
            self.accept_suggestion()

    def accept_suggestion(self):
        if not self.supported or not self.correction:
            return

        success = replace_text(
            self.processing,
            self.correction
        )

        if success:
            self.popup.hide()
            self.correction = ""

    def shutdown(self):
        self.timer.stop()
        self.monitor.requestInterruption()
        self.monitor.wait()

        if self.worker:
            self.worker.wait()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    writemate = WriteMate()
    app.aboutToQuit.connect(writemate.shutdown)

    sys.exit(app.exec())