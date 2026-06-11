import mss
from PIL import Image
from io import BytesIO


def capture_screen() -> bytes:
    with mss.mss() as sct:
        monitor = sct.monitors[0]
        screenshot = sct.grab(monitor)
        img = Image.frombytes("RGB", screenshot.size, screenshot.rgb)
        buffer = BytesIO()
        img.save(buffer, format="PNG")
        return buffer.getvalue()
