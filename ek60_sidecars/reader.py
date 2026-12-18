"""Read the .idx and .bot files that a Simrad EK60 echosounder writes next to its .raw files.

Both are a sequence of datagrams. Each datagram is stored as

    int32 length | payload | int32 length

and the payload starts with a 4-character type and a Windows FILETIME (100 ns ticks
since 1601). All values are little-endian.

    IDX0: type, time, uint32 file offset, double vessel distance, double lat, double lon
    BOT0: type, time, int32 channel count, one double depth per channel
"""

import struct
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

FILETIME_EPOCH = datetime(1601, 1, 1, tzinfo=timezone.utc)


@dataclass
class Ping:
    time: datetime
    lat: float
    lon: float
    depths: tuple = ()  # bottom depth in metres, one value per frequency channel


def datagrams(data):
    """Yield each complete payload. A cut-off datagram at the end is ignored."""
    position = 0
    while position + 4 <= len(data):
        (length,) = struct.unpack_from("<i", data, position)
        start = position + 4
        if length <= 0 or start + length > len(data):
            return
        yield data[start : start + length]
        position = start + length + 4


def _ticks(payload):
    return struct.unpack_from("<Q", payload, 4)[0]


def _to_datetime(ticks):
    return FILETIME_EPOCH + timedelta(microseconds=ticks // 10)


def parse_positions(data):
    """{ticks: (lat, lon)} from the contents of an .idx file."""
    positions = {}
    for payload in datagrams(data):
        if payload[:4] == b"IDX0" and len(payload) >= 40:
            _offset, _distance, lat, lon = struct.unpack_from("<Iddd", payload, 12)
            positions[_ticks(payload)] = (lat, lon)
    return positions


def parse_depths(data):
    """{ticks: (depth, ...)} from the contents of a .bot file."""
    depths = {}
    for payload in datagrams(data):
        if payload[:4] == b"BOT0":
            (channels,) = struct.unpack_from("<i", payload, 12)
            depths[_ticks(payload)] = struct.unpack_from(f"<{channels}d", payload, 16)
    return depths


def read_track(idx_data, bot_data=b""):
    """Join the two files on ping time and return a list of Pings in time order."""
    depths = parse_depths(bot_data)
    return [
        Ping(_to_datetime(ticks), lat, lon, depths.get(ticks, ()))
        for ticks, (lat, lon) in sorted(parse_positions(idx_data).items())
    ]
