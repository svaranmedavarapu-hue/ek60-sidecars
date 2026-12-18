"""List and download sidecar files from NOAA's public water-column sonar bucket."""

import re
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from .reader import read_track

BUCKET = "https://noaa-wcsd-pds.s3.amazonaws.com"


def fetch(url):
    with urllib.request.urlopen(url, timeout=60) as response:
        return response.read()


def list_files(prefix):
    """Every key under a prefix. S3 returns at most 1000 at a time, so follow the tokens."""
    keys, token = [], None
    while True:
        query = {"list-type": "2", "prefix": prefix}
        if token:
            query["continuation-token"] = token
        page = fetch(f"{BUCKET}/?{urllib.parse.urlencode(query)}").decode()
        keys += re.findall(r"<Key>([^<]*)</Key>", page)
        match = re.search(r"<NextContinuationToken>([^<]*)<", page)
        if not match:
            return keys
        token = match.group(1)


def cruise_track(ship, cruise, name=""):
    """Download a cruise's sidecars and return their pings in time order.

    Cruises can have thousands of files, including short noise tests, so name limits the
    download to files that start with it, e.g. "SaKe2015-D20150701" for one day.
    """
    keys = set(list_files(f"data/raw/{ship}/{cruise}/EK60/"))
    index_files = sorted(
        key for key in keys if key.endswith(".idx") and key.split("/")[-1].startswith(name)
    )

    def read_pair(idx_key):
        bot_key = idx_key.removesuffix(".idx") + ".bot"
        bot_data = fetch(f"{BUCKET}/{bot_key}") if bot_key in keys else b""
        return read_track(fetch(f"{BUCKET}/{idx_key}"), bot_data)

    with ThreadPoolExecutor(8) as pool:
        pings = [ping for track in pool.map(read_pair, index_files) for ping in track]
    return sorted(pings, key=lambda ping: ping.time)
