import struct
from datetime import datetime, timezone

from ek60_sidecars.reader import FILETIME_EPOCH, datagrams, parse_depths, read_track


def ticks(time):
    return int((time - FILETIME_EPOCH).total_seconds()) * 10_000_000


def wrap(payload):
    length = struct.pack("<i", len(payload))
    return length + payload + length


def idx(time, lat, lon):
    return wrap(b"IDX0" + struct.pack("<QIddd", ticks(time), 0, 0.0, lat, lon))


def bot(time, *depths):
    return wrap(b"BOT0" + struct.pack(f"<Qi{len(depths)}d", ticks(time), len(depths), *depths))


T1 = datetime(2015, 7, 1, 12, 0, 0, tzinfo=timezone.utc)
T2 = datetime(2015, 7, 1, 12, 0, 2, tzinfo=timezone.utc)


def test_positions_and_depths_are_joined_on_time():
    track = read_track(idx(T1, 44.5, -124.9) + idx(T2, 44.6, -125.0), bot(T2, 510.5, 511.0))
    assert [p.time for p in track] == [T1, T2]
    assert (track[0].lat, track[0].lon, track[0].depths) == (44.5, -124.9, ())
    assert track[1].depths == (510.5, 511.0)


def test_track_is_sorted_by_time():
    track = read_track(idx(T2, 2, 2) + idx(T1, 1, 1))
    assert [p.lat for p in track] == [1, 2]


def test_truncated_file_keeps_the_complete_datagrams():
    data = idx(T1, 44.5, -124.9) + idx(T2, 44.6, -125.0)[:20]
    assert len(list(datagrams(data))) == 1


def test_other_datagram_types_are_skipped():
    assert len(read_track(wrap(b"CON0" + bytes(60)) + idx(T1, 1, 1))) == 1


def test_bottom_file_with_no_channels():
    assert list(parse_depths(bot(T1)).values()) == [()]


def test_empty_file():
    assert read_track(b"") == []
