"""Export the 120 s to 72 s timeline. Standard Python 3, no video dependencies."""
import csv
import sys

# Output beat (s), speed after ramp, half-width of ramp (s).
KEYS = [
    (0, 2, 0),
    (0.75, 1, 0.57),
    (6, 2, 0.82),
    (8.25, 1, 0.7),
    (10.5, 3, 0.78),
    (12, 2, 0.63),
    (15.75, 1, 0.98),
    (21.75, 2, 0.93),
    (24, 3, 0.69),
    (25.5, 2, 0.66),
    (27, 1, 0.78),
    (31.5, 2, 0.65),
    (33, 1, 0.67),
    (35.25, 2, 0.77),
    (36.75, 3, 0.66),
    (38.25, 1, 0.81),
    (42, 3, 1.17),
    (45, 1, 0.82),
    (46.5, 2, 0.66),
    (51, 1, 0.94),
    (54, 2, 0.9),
    (57, 1, 0.71),
    (58.5, 3, 0.77),
    (60, 2, 0.66),
    (61.5, 1, 0.8),
    (64.5, 2, 0.68),
    (66, 3, 0.78),
    (69, 1, 1.48),
]


def map_time(t, keys=KEYS):
    previous = keys[0][1]
    source, speed = previous * t, previous
    for beat, new, width in keys[1:]:
        u = min(1, max(0, (t - beat + width) / (2 * width)))
        source += (new-previous) * (2*width*u**4*(2.5-3*u+u*u) + max(0,t-beat-width))
        speed += (new-previous) * u**3*(10-15*u+6*u*u)
        previous = new
    return source, speed


def export(stream, fps=60):
    values = [map_time(i/fps) for i in range(72*fps+1)]
    assert abs(values[-1][0]-120) < 1e-6, "Expected 120 seconds of input"
    assert all(a[0] < b[0] for a,b in zip(values,values[1:]))
    w = csv.writer(stream, lineterminator='\n')
    w.writerow(['output_frame_0','output_s','source_s','source_frame_0','speed'])
    for i,(s,v) in enumerate(values[:-1]):
        w.writerow([i, f'{i/fps:.6f}', f'{s:.6f}', f'{s*fps:.6f}', f'{v:.6f}'])


if __name__ == '__main__':
    export(sys.stdout)
