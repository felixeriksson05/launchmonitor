import argparse
import struct
import sys
import time
import json
 
import serial


cli = serial.Serial("/dev/ttyUSB0", 115200, timeout=1)    # command port (CLI)
data = serial.Serial("/dev/ttyUSB1", 921600, timeout=1)   # data port

CFG = """
sensorStop
flushCfg
dfeDataOutputMode 1
channelCfg 15 1 0
adcCfg 2 1
adcbufCfg -1 0 1 1 1
profileCfg 0 60 3 2 9 0 0 100 1 64 10000 0 0 158
chirpCfg 0 0 0 0 0 0 0 1
frameCfg 0 0 128 0 10 1 0
lowPower 0 0
guiMonitor -1 1 0 0 0 0 0
cfarCfg -1 0 2 8 4 3 0 15 1
cfarCfg -1 1 0 4 2 3 1 15 1
multiObjBeamForming -1 1 0.5
clutterRemoval -1 1
calibDcRangeSig -1 0 -5 8 256
extendedMaxVelocity -1 0
bpmCfg -1 0 0 1
lvdsStreamCfg -1 0 0 0
compRangeBiasAndRxChanPhase 0.0 1 0 1 0 1 0 1 0 1 0 1 0 1 0 1 0 1 0 1 0 1 0 1 0
measureRangeBiasAndRxChanPhase 0 1.5 0.2
CQRxSatMonitor 0 3 5 121 0
CQSigImgMonitor 0 127 4
analogMonitor 0 0
aoaFovCfg -1 -30 30 -90 90
cfarFovCfg -1 0 0.3 10.0
cfarFovCfg -1 1 -100 100
calibData 0 0 0
sensorStart
"""

MAGIC = b"\x02\x01\x04\x03\x06\x05\x08\x07"


def frames(data):
    buf = b""
    while True:
        buf += data.read(data.in_waiting or 1)
        i = buf.find(MAGIC)
        if i < 0 or len(buf) < i + 40:
            continue
        total_len, = struct.unpack_from("<I", buf, i + 12)
        if len(buf) < i + total_len:
            continue
        pkt, buf = buf[i:i + total_len], buf[i + total_len:]
        n_obj, = struct.unpack_from("<I", pkt, 28)
        points = [struct.unpack_from("<4f", pkt, 48 + 16 * k) for k in range(n_obj)]
        yield points



def set_cfg():
    for line in CFG.strip().splitlines():
        line.strip()
        if line and not line.startswith("%"):
            cli.write((line + "\n").encode())
            time.sleep(0.05)


def main():
    start = time.time()
    n = 0
    with open(f"data/shot_{int(start)}.jsonl", "w") as f:
        try:
            for pts in frames(data):
                t = time.time() - start
                if t > 10:
                    break
                f.write(json.dumps({"t": t, "pts": pts}) + "\n")
                n += 1
        finally:
            cli.write(b"sensorStop\n")
    print(f"{n} frames saved")

if __name__ == "__main__":
    set_cfg()
    main()