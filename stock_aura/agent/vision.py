# Stock Aura - Vision Module
import mss
from PIL import Image
import threading

def capture_screen():
    """Captures the primary screen and returns a PIL Image."""
    with mss.mss() as sct:
        # Get the primary monitor
        monitor = sct.monitors[1]
        
        # Grab the data
        sct_img = sct.grab(monitor)
        
        # Convert to PIL Image
        img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
        return img
