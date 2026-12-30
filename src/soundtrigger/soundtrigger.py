from signal import pause
from gpiozero import DigitalInputDevice
import time

last_hit = 0


def on_sound():
    global last_hit
    now = time.monotonic()
    if now - last_hit > 1:
        last_hit = now
        return True
    return False



def main():
    on_sound()
    pause()

if __name__ == "__main__":
    main()