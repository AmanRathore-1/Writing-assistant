import time
import uiautomation as auto

from PySide6.QtCore import QThread, Signal


class TextMonitor(QThread):
    detected = Signal(str)
    status = Signal(str)

    # Initially support the Notepad control confirmed in your test.
    SUPPORTED_CLASSES = {"RichEditD2DPT"}

    def run(self):
        previous_text = ""
        last_sent_text = ""
        changed_at = time.monotonic()
        last_focus = ""

        with auto.UIAutomationInitializerInThread():
            while not self.isInterruptionRequested():
                try:
                    control = auto.GetFocusedControl()

                    if not control:
                        self.msleep(300)
                        continue

                    control_type = control.ControlTypeName
                    class_name = control.ClassName
                    name = control.Name

                    focus_info = (
                        f"{control_type} | {class_name} | {name}"
                    )

                    if focus_info != last_focus:
                        print("FOCUS:", focus_info, flush=True)
                        last_focus = focus_info

                    # Ignore VS Code terminal and other unsupported controls.
                    if class_name not in self.SUPPORTED_CLASSES:
                        previous_text = ""
                        last_sent_text = ""
                        self.status.emit(
                            "Waiting for supported Notepad text field..."
                        )
                        self.msleep(300)
                        continue

                    if control.IsPassword:
                        previous_text = ""
                        last_sent_text = ""
                        self.msleep(300)
                        continue

                    text = ""

                    # Read actual document text.
                    try:
                        pattern = control.GetTextPattern()

                        if pattern:
                            text = pattern.DocumentRange.GetText(-1)

                    except Exception as error:
                        print("TextPattern error:", error, flush=True)

                    text = (text or "").strip()

                    self.status.emit(
                        f"Notepad detected | {len(text)} characters"
                    )

                    if text != previous_text:
                        previous_text = text
                        changed_at = time.monotonic()

                    elif (
                        len(text) >= 8
                        and text != last_sent_text
                        and time.monotonic() - changed_at >= 1.5
                    ):
                        last_sent_text = text

                        print(
                            "TEXT DETECTED:",
                            repr(text),
                            flush=True
                        )

                        self.detected.emit(text)

                except Exception as error:
                    self.status.emit(
                        f"Detection error: {error}"
                    )
                    print("MONITOR ERROR:", repr(error), flush=True)

                self.msleep(300)