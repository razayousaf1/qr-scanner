import cv2
from pyzbar.pyzbar import decode
import webbrowser
import os
import re
import subprocess
import platform

def beep():
    system = platform.system()
    if system == "Windows":
        import winsound
        winsound.Beep(1000, 200)  # frequency, duration
    elif system == "Darwin":  # macOS
        os.system('say "scan complete"')  # mac voice alert
        # Or a beep sound: os.system('printf "\\a"')
    else:  # Linux
        os.system('paplay /usr/share/sounds/freedesktop/stereo/complete.oga 2>/dev/null || printf "\\a"')

cap = cv2.VideoCapture(0)
opened_items = set()

while True:
    success, frame = cap.read()
    if not success:
        break

    decoded_objects = decode(frame)
    for obj in decoded_objects:
        data = obj.data.decode('utf-8').strip()
        print(f"Found: {data}")

        if data not in opened_items:
            beep()  # Play beep when new code is found

            if re.match(r'^https?://', data):
                webbrowser.open(data)
                print("[ACTION] Opening link in browser...")
            elif os.path.isfile(data):
                os.startfile(data) if os.name == 'nt' else subprocess.run(['open', data])
                print(f"[ACTION] Opening file: {data}")
            elif data.startswith("cmd:"):
                command = data[4:]
                subprocess.run(command, shell=True)
                print(f"[ACTION] Running command: {command}")
            else:
                print(f"[INFO] Text content: {data}")

            opened_items.add(data)

        pts = [(point.x, point.y) for point in obj.polygon]
        for i in range(len(pts)):
            cv2.line(frame, pts[i], pts[(i + 1) % len(pts)], (0, 255, 0), 3)

        x, y = pts[0]
        cv2.putText(frame, data, (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)

    cv2.imshow("Smart QR/Barcode Scanner", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
