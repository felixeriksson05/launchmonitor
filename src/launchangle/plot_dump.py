import struct
import sys
import time
import serial

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HEADER = struct.Struct("<4sHHHBBHBBHH")
BIN_SIZE = 0.0469      # metres per distance bin

def dump_to_strength(path):
    dump = open(path, "rb").read()
    (magic, version, n_frames, chirps, n_tx, n_rx,
    n_bins, fmt, pad, trigger, period_us) = HEADER.unpack_from(dump, 0) # 20 bytes

    # Info per frame
    rows = []
    for i in range(n_frames):
        rows.append([struct.unpack_from("<BBH", dump, 44 + 4*i)])

    # Raw data comes at byte 140
    # Q, I, Q, I... Q = height, I = length
    raw = np.frombuffer(dump, dtype="<i2", offset=140) # Pairs of (Q, I)
    raw = raw.reshape(n_frames, chirps, n_rx, n_bins, 2)

    Q = raw[..., 0]
    I = raw[..., 1]
    data = I + 1j * Q


    data = data.reshape(n_frames, chirps // n_tx, n_tx, n_rx, n_bins)

    moving = data - data.mean(axis=1, keepdims=True)

    strength = np.abs(moving).mean(axis=(1, 2, 3)) # 3 directions to one

    return strength, rows, moving


# Config moves at frame 9 and 16
def draw(strength):
    image = np.full((24, 100), np.nan)
    image[0:9,   20:73]  = strength[0:9]
    image[9:16,  32:85]  = strength[9:16]
    image[16:24, 47:100] = strength[16:24]

    plt.figure()
    plt.imshow(image.T, aspect="auto", origin="lower")
    plt.xlabel("time")
    plt.ylabel("distance")
    plt.colorbar(label="strength")
    plt.savefig("moving2.png")

