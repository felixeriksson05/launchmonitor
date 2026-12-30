import queue
import threading
import time
from collections import deque
from pathlib import Path
 
import requests
from gpiozero import DigitalInputDevice
 
from ballspeed.ballspeed import cli, data, frames, set_cfg
from ballspeed.find_ball import find_ball
from launchangle.launchangle import get_launchangle
from launchangle.read_dump import open_radar, read_dump
from launchangle.read_dump import set_cfg as set_angle_cfg
from launchmonitor.src.soundtrigger.soundtrigger import on_sound

 
import serial


ANGLE_CFG = "configs" / "iwr6843_l3dump_wide_24f3ms_53bin_iq16.cfg"
ANGLE_PORT = "/dev/ttyUSB2"

def get_dump(mic, radar, shot):
    mic.wait_for_active()
    shot["time"] = time.monotonic()
    shot["dump"] = read_dump(radar)

def get_ballspeed():
    trigger_now = None
    buffer = deque()
    data.reset_input_buffer()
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
        return ball_speed
        
def live(mic, radar):
    while True:
        shot = {}
        thread = threading.Thread(target=get_dump, args=(mic, radar, shot), daemon=True)
        thread.start()
        print("Ready")
 
        ball_speed = get_ballspeed(shot)
        print(f"Ball speed: {ball_speed}")
 
        thread.join()
        dump = shot.get("dump")
        if dump is not None and ball_speed is not None:
            angle = get_launchangle(dump, ball_speed)
            if angle is not None:
                print(f"Launch angle: {angle}")
    
            

if __name__ == "__main__":
    angle_radar = open_radar(ANGLE_PORT)
    set_angle_cfg(angle_radar, ANGLE_CFG)
    set_cfg()
    mic = DigitalInputDevice(27, pull_up=None, active_state=True)
    
    print("Ready")
    try:
        live(mic, angle_radar)
    finally:
        cli.write(b"sensorStop\n")

     