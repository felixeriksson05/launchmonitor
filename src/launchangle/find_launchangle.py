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
        

def find_angle(moving, point):
    frame = point[2]
    step = point[3]

    total = 0
    for round_nr in range(12):
        for antenna in range(3):
            this_one = moving[frame][round_nr][0][antenna][step]
            next_one = moving[frame][round_nr][0][antenna + 1][step]
            total += next_one * np.conj(this_one)

    difference = np.degrees(np.angle(total))
    return np.degrees(np.arcsin(difference / 180))

def find_angels(moving, track):
    angles = []
    for point in track:
        angle = find_angle(moving, point)
        angles.append(angle)
    return angles


def find_pos(track,angle):
    forwards = []
    heights = []
    for point, angle in zip(track,angle):
        radian = np.radians(angle)
        forward = point[1] * np.cos(radian)
        height = point[1] * np.sin(radian)
        forwards.append(forward)
        heights.append(height)
    return forwards,heights



def find_launchangle(forward, height):
    slope, start = np.polyfit(forward, height, 1)
    angle = np.degrees(np.arctan(slope))
    return angle
