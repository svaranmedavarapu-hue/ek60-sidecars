# ek60-sidecars

Gets a research ship's track and the water depth under it, without downloading the sonar data.

NOAA's fishery survey ships record with Simrad EK60 echosounders, and the raw recordings are
public but very large. Next to each `.raw` file are two small ones: `.idx`, with the time and
position of every ping, and `.bot`, with the bottom depth. For a map of where the ship went and
how deep it was, those are enough. This reads both with only the Python standard library.

```
python -m ek60_sidecars Bell_M._Shimada SH1507 track.csv --name SaKe2015-D2015072
```

```
442863 pings, 2015-07-20 to 2015-07-26
```

That is a week of the 2015 hake survey off southern Oregon and northern California. It took
about two and a half minutes.

![Ship track coloured by bottom depth](examples/track.png)

The grey line is where the depth isn't usable. In deep water the sounder often locks on to fish or
noise and reports a bottom that is far too shallow. `examples/plot_track.py` only keeps depths that
are steady and agree on two frequencies, which removes most of those, though not every one. The CSV
has the unfiltered values, and 0 means no bottom was detected.

From Python:

```python
from ek60_sidecars.reader import read_track

with open("file.idx", "rb") as idx, open("file.bot", "rb") as bot:
    pings = read_track(idx.read(), bot.read())
```

The file layout is described at the top of `reader.py`. Some cruises have no sidecar files,
including the ones recorded with the newer EK80.

Run the tests with `pytest`. Data:
[NOAA Water-Column Sonar Data Archive](https://registry.opendata.aws/ncei-wcsd-archive/).
