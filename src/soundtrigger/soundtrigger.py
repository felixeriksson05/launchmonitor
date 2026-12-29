from signal import pause
from gpiozero import DigitalInputDevice
import time

last_hit = 0


def on_sound():
    global last_hit
    now = time.monotonic()
    if now - last_hit > 1:
        last_hit = now
        print("Hit")

mic = DigitalInputDevice(27, pull_up=None, active_state=True)
mic.when_activated = on_sound
pause()