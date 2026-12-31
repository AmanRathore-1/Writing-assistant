import ctypes
import time
import uiautomation as auto

from PySide6.QtWidgets import QApplication

user32 = ctypes.windll.user32

VK_CONTROL = 0x11
VK_V = 0x56
KEYEVENTF_KEYUP = 0x0002


def replace_text(original, correction):
    try:
        control = auto.GetFocusedControl()

        if not control:
            return False

        if control.ClassName != "RichEditD2DPT":
            return False

        if control.IsPassword:
            return False

        pattern = control.GetTextPattern()

        if not pattern:
            return False

        document = pattern.DocumentRange
        current = document.GetText(-1)

        # Never replace text that changed after the suggestion.
        if current.strip() != original.strip():
            print("Text changed. Replacement cancelled.")
            return False

        # Preserve surrounding whitespace.
        leading = current[:len(current) - len(current.lstrip())]
        trailing = current[len(current.rstrip()):]

        replacement = leading + correction + trailing

        document.Select()

        clipboard = QApplication.clipboard()
        clipboard.setText(replacement)

        time.sleep(0.1)

        # Paste the accepted correction.
        user32.keybd_event(VK_CONTROL, 0, 0, 0)
        user32.keybd_event(VK_V, 0, 0, 0)
        user32.keybd_event(VK_V, 0, KEYEVENTF_KEYUP, 0)
        user32.keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0)

        print("Correction accepted.", flush=True)
        return True

    except Exception as error:
        print("Replacement error:", error, flush=True)
        return False