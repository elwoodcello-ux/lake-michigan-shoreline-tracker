# Lake Michigan Shoreline Tracker

Measuring how far the West Michigan shoreline moved as Lake Michigan
rose from 2013 to 2020, using satellite imagery and Google Earth Engine.

**Status:** early prototype

## Why I'm building this

I grew up on this beach. In high school I was out there surfing almost every chance I got. Before that I spent my summers playing on the dunes and sailing on Lake Macatawa.

Then the water came up in 2019 and 2020. I watched the beach shrink until there was barely room to go on walks. The stairs down to a dock on Macatawa washed out, and a boat launch near downtown went underwater.

This project is my way of measuring what we lost, and seeing how satellite tracking could help protect the shoreline going forward.

## First result

Along 6.7 km of shoreline north of Holland State Park, the waterline moved
inland an average of about 52 m between summer 2013 and summer 2020.

![Red pixels were land in 2013 and water in 2020](images/first-result.png)

*Red: land in 2013, water in 2020. Yellow: the stretch I measured. The
scattered red inland is outside that stretch and isn't counted.*

This is a rough estimate: one Landsat image per year, counted in whole
30 m pixels. It measures waterline position, so it includes flooding as
well as erosion.

## How it works

1. Pick the least cloudy summer Landsat 8 image for each year
2. Classify land and water with a water index (green vs. shortwave infrared)
3. Find pixels that were land in 2013 and water in 2020
4. Divide the flooded area by the shoreline length

The code is in [`explore/first-look.js`](explore/first-look.js) and runs in
the [Earth Engine Code Editor](https://code.earthengine.google.com).

## A bug I hit

My first map showed a huge red block in the middle of the lake, as if deep water had been dry land in 2013.

I checked a pixel there. Its green value was 0.021 and its infrared value was 0.029. Both are close to zero, but my water index only compares the two, so the slightly higher infrared made it look like land.

I fixed it by adding a second check: a pixel only counts as land in 2013 if its infrared value is above 0.05. The block disappeared and the shoreline stayed.

## Next steps

- Use many images per year instead of one
- Sub-pixel waterline detection
- Compare against published measurements
- Public map with a year slider