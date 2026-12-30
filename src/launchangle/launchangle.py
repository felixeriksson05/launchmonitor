from launchmonitor.src.launchangle.find_launchangle import find_track, find_pos, find_points, find_angels, find_launchangle
from launchmonitor.src.launchangle.plot_dump import dump_to_strength
def get_launchangle(dump, ball_speed):
    moving, strength, rows = dump_to_strength(dump)     # bytes → tables
    points = find_points(strength, rows)            # everything that moves
    track = find_track(points, ball_speed)          # only the ball
    if len(track) < 4:
        return None                                 # no ball found
    angles = find_angels(moving, track)             # angle to each point
    forwards, heights = find_pos(track, angles)     # position of each point
    return find_launchangle(forwards, heights)      # the slope = launch angle