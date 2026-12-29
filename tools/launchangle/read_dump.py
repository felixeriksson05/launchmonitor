
import struct
import sys
import time
import serial

MAGIC = b"ILD1"
DUMP_SIZE = 732812

def open_radar(port="/dev/ttyUSB0"):
    radar = serial.Serial()
    radar.port = port
    radar.baudrate = 1041667
    radar.timeout = 0.3
    radar.dtr = False 
    radar.rts = False
    radar.open()
    return radar

def set_cfg(radar, cfg):
    send_command(radar, "sensorStop", wait=3)
    send_command(radar, "flushCfg")
    for line in open(cfg):
        line = line.strip()
        if line and not line.startswith("%") and line not in ("sensorStop", "flushCfg"):
            send_command(radar, line, wait=6)


def send_command(radar, command, wait=2.0):
    radar.reset_input_buffer()
    radar.write((command + "\n").encode())
    answer = b""
    end = time.monotonic() + wait
    while time.monotonic() < end:
        answer += radar.read(radar.in_waiting or 1)
        if b"Done" in answer:
            return
        if b"Error" in answer:
            break
    raise RuntimeError(f"{command!r} failed: {answer.decode(errors='replace')}")

def read_dump(radar, timeout=20):
    radar.reset_input_buffer()
    radar.write(b"l3dump\n")
    buf = bytearray()
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        buf += radar.read(radar.in_waiting or 1)
        start = buf.find(MAGIC)
        if start < 0:
            continue
        stop = start + DUMP_SIZE
        if len(buf) >= stop and b"Done" in buf[stop:]:
            return bytes(buf[start:stop])
    raise TimeoutError()

if __name__ == "__main__":
    radar = open_radar()
    set_cfg(radar, "/configs/iwr6843_l3dump_wide_24f3ms_53bin_iq16.cfg") #openflight config
    time.sleep(1)
    print("Recording ...")
    dump = read_dump(radar)
    send_command(radar, "sensorStop", wait=3)
 
    with open("data/dump_2.bin", "wb") as f:
        f.write(dump)
    print(f"Saved {len(dump)} bytes")