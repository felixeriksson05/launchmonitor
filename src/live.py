import time
from collections import deque

from launchmonitor.src.ballspeed.ballspeed import cli, data, frames, set_cfg
from launchmonitor.src.ballspeed.find_ball import find_ball

 
import serial




def live():
    trigger_now = None
    buffer = deque()
    
    for pts in frames(data):
        now = time.monotonic()
        for x,y,z,v in pts:
            length = (x*x + y*y + z*z) ** 0.5
            buffer.append((now, length, v))
        while buffer and now - buffer[0][0] > 1.5:
            buffer.popleft()
                
        if trigger_now == None and any(v > 4 for x,y,z,v in pts):
                trigger_now = now
        
        if trigger_now is not None and now - trigger_now > 0.7:
            ball_speed = find_ball(buffer)

            print(f"Ballspeed: {ball_speed} m/s")
            buffer.clear()
            trigger_now = None
        


if __name__ == "__main__":
    set_cfg()
    print("Ready")
    try:
        live()
    finally:
        cli.write(b"sensorStop\n")

     