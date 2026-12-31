import time
import uiautomation as auto

print("Open Notepad and type within 10 seconds.")
time.sleep(10)

for _ in range(20):
    try:
        control = auto.GetFocusedControl()

        if not control or control.IsPassword:
            print("Field ignored")
        elif control.ControlTypeName != "EditControl":
            print("Not an edit field")
        else:
            pattern = control.GetTextPattern()

            if pattern:
                text = pattern.DocumentRange.GetText(4000)
                print("Detected:", repr(text))
            else:
                print("Text pattern unavailable")

    except Exception as e:
        print("Error:", e)

    time.sleep(1)