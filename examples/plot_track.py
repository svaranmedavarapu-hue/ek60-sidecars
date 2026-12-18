"""Plot a CSV written by ek60_sidecars.

    python examples/plot_track.py track.csv track.png
"""

import csv
import math
import sys

import matplotlib.pyplot as plt
import numpy as np

WINDOW = 31  # pings, about 30 seconds
TOLERANCE = 0.05


def reliable_bottom(first, second):
    """True where the sounder was following the sea floor.

    In deep water it often locks on to fish or noise and reports a bottom that is far too
    shallow. Those depths jump around, while the real sea floor changes slowly and looks the
    same on two frequencies.
    """
    agree = (second >= 10) & (np.abs(first - second) <= TOLERANCE * second)

    padded = np.pad(second, WINDOW // 2, mode="edge")
    windows = np.lib.stride_tricks.sliding_window_view(padded, WINDOW)
    median = np.median(windows, axis=1)
    close = np.abs(windows - median[:, None]) <= TOLERANCE * median[:, None]
    steady = close.mean(axis=1) >= 0.9
    return agree & steady & (np.abs(second - median) <= TOLERANCE * median)


def main(source, output):
    with open(source) as f:
        rows = list(csv.DictReader(f))
    lat, lon, first, second = (
        np.array([float(row[name] or 0) for row in rows])
        for name in ("lat", "lon", "depth_1_m", "depth_2_m")
    )
    good = reliable_bottom(first, second)
    print(f"{good.sum()} of {len(rows)} pings have a reliable bottom depth")

    fig, ax = plt.subplots(figsize=(5, 7))
    ax.plot(lon, lat, color="0.8", lw=1)
    points = ax.scatter(lon[good], lat[good], c=second[good], s=3, cmap="viridis_r")
    ax.set_aspect(1 / math.cos(math.radians(lat.mean())))
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    fig.colorbar(points, label="Bottom depth (m)", shrink=0.8)
    fig.tight_layout()
    fig.savefig(output, dpi=150)


if __name__ == "__main__":
    main(*sys.argv[1:3])
