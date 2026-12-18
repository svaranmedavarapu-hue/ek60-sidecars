"""Write a cruise's track and bottom depth to CSV.

    python -m ek60_sidecars Bell_M._Shimada SH1507 track.csv --name SaKe2015-D201507
"""

import argparse
import csv

from .noaa import cruise_track


def main():
    parser = argparse.ArgumentParser(
        prog="ek60_sidecars", description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("ship")
    parser.add_argument("cruise")
    parser.add_argument("output")
    parser.add_argument("--name", default="", help="only files whose name starts with this")
    args = parser.parse_args()

    pings = cruise_track(args.ship, args.cruise, args.name)
    if not pings:
        parser.error("no EK60 sidecar files found for that ship and cruise")

    channels = max(len(ping.depths) for ping in pings)
    with open(args.output, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["time", "lat", "lon"] + [f"depth_{i + 1}_m" for i in range(channels)])
        for ping in pings:
            writer.writerow([ping.time.isoformat(), ping.lat, ping.lon, *ping.depths])
    print(f"{len(pings)} pings, {pings[0].time:%Y-%m-%d} to {pings[-1].time:%Y-%m-%d}")


if __name__ == "__main__":
    main()
