<script setup>
import { withBase } from 'vitepress'
</script>

# Trace a GPS circuit of Lake Ginninderra

A GPS log records a sequence of places and times. To draw the route around Lake Ginninderra in Canberra, connect the fixes in recording order and color the resulting line by elapsed time. Then compare the distance along the sampled track with the distance between its ends.

![A GPS track loops around Lake Ginninderra. Its color changes with elapsed time and the two ends almost meet.](/learn/figures/lake-gps-track.webp)

## Run it

The Express version requires a VTK build with `vtkmodules.express`.

Download the script and CSV to the same directory. Keep the original filename `LakeGininderra.csv` so the script can find it. [Python setup](/getting-started/python#installation) · <a :href="withBase('/learn/examples/express/lake-gps-track-express.py')" download>Download lake-gps-track-express.py</a> · <a :href="withBase('/learn/examples/lake-gps-track.py')" download>Download lake-gps-track.py</a> · [Download LakeGininderra.csv (143 KiB)](https://gitlab.kitware.com/vtk/vtk-examples/-/raw/0d392f8f7ae714190bba2b787b1a63319892695e/src/Testing/Data/LakeGininderra.csv?inline=false)

::: code-group

```sh [VTK Express]
python lake-gps-track-express.py
```

```sh [VTK pipeline]
python lake-gps-track.py
```

:::

::: code-group

<<< @/public/learn/examples/express/lake-gps-track-express.py{python} [VTK Express]

<<< @/public/learn/examples/lake-gps-track.py{python} [VTK pipeline]

:::

## Read the track

Easting and northing are projected coordinates in meters. Subtracting the first fix moves the origin to the start of the walk and preserves distances. The connectivity array lists all 760 point IDs in time order. The offsets `[0, 760]` give VTK **one polyline** spanning all the fixes. The `Minutes` point array lets the renderer interpolate color between consecutive observations.

Summing the 759 horizontal segments gives **7.16 km** over **83.85 minutes**. Joining only the first and last fixes gives **17.1 m**. The track stays open so the gap between those recorded positions remains part of the result.

**Try sampling less often.** After reading the CSV, add `fixes = fixes[::10] + [fixes[-1]]` to keep every tenth observation and the final fix. The endpoint separation stays the same, but longer chords cut across bends and shorten the measured route. The December 6, 2026 wheel prints the measurements, then rejects the `node_values` used to color the start, midpoint in time, and finish. [Tested VTK build](./#pythonic-examples) · [VTK Examples GPS track and data](https://examples.vtk.org/site/Python/IO/CSVReadEdit1/)
