import json


def find_trajectory(point, points):
    track = [point]
    for t, vector, v in points:
        dt = t - track[-1][0]
        if dt <= 0:
            continue
        if dt > 0.3:
            break
        expected_value = track[-1][1] + track[-1][2] * dt
        if(abs(vector - expected_value) < 0.3 and abs(v - track[0][2]) < 1.65):
            track.append((t,vector,v))
    return track



def find_ball(points):
    best = None
    for i in points:
        if(i[2] < 4):
            continue
        suspected_points = find_trajectory(i, points)
        length = suspected_points[-1][1] - suspected_points[0][1]
        if(len(suspected_points) < 5 or length < 3):
            continue 
        speed = length / (suspected_points[-1][0] - suspected_points[0][0])
        if speed < 4:
            continue
        print(f"{len(suspected_points)} points, {suspected_points[0][1]:.1f} -> {suspected_points[-1][1]:.1f} m, {speed:.1f} m/s")

        



def load(path):
    points = []
    for line in open(path):
        frame = json.loads(line)
        for x, y, z, v in frame["pts"]:
            points.append((frame["t"], (x*x + y*y + z*z) ** 0.5, v))
    return points

def main():
    find_ball(load("launchmonitor/data/shot_1798378586.jsonl"))

if __name__ == "__main__":
    main()