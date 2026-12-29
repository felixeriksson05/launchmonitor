import numpy as np
import time

BIN_SIZE = 0.0469      # metres per distance bin

def find_points(strength, rows):
    result = []
    for i in range(len(strength)):
        median = np.median(strength[i])
        for k in range(len(strength[i])):
            if strength[i][k] > 1.5 * median:
                distance = (rows[i][0] + k) * BIN_SIZE
                result.append((i*0.003, distance, i, k))
    return result

def find_track(points, ballspeed):
    best = []
    now = time.monotonic()
    for start in points:
        track = [start]
        for point in points:
            dt = point[0] - track[-1][0]
            expected = track[-1][1] + ballspeed * dt
            if dt <= 0:
                continue
            if dt > 0.01:
                break
            if abs(point[1] - expected) < 0.1:
                track.append(point)
        if len(track) > len(best):
            best = track
    return best
        



