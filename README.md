# Lake Michigan Shoreline Tracker

Measuring how far the West Michigan shoreline moved as Lake Michigan
rose from 2013 to 2020, using satellite imagery and Google Earth Engine.

**Status:** early prototype

## Why I'm building this

I grew up on this beach. In high school I was out there surfing almost every chance I got. Before that I spent my summers playing on the dunes and sailing on Lake Macatawa.

Then the water came up in 2019 and 2020. I watched the beach shrink until there was barely room to go on walks. The stairs down to a dock on Macatawa washed out, and a boat launch near downtown went underwater.

This project is my way of measuring what we lost, and seeing how satellite tracking could help protect the shoreline going forward.

## Results

![Line chart of average shoreline retreat near Holland, Michigan, by summer from 2013 to 2025](images/retreat-by-year.png)

Along 6.7 km of shoreline north of Holland State Park, the waterline moved inland about 47 m between summer 2013 and summer 2020. By 2025 about half of that had come back.

2015 is missing because clouds hid two thirds of the shoreline all summer.

These numbers measure where the waterline is, so they include flooding as well as erosion. They're still a rough estimate, because each Landsat pixel is 30 m wide.

My first version used one image per year and got 52 m. This is the map from that version:

![Map with red pixels along the Holland shoreline that were land in 2013 and water in 2020](images/first-result.png)

## How it works

1. Take every summer Landsat 8 image under 80% cloud cover and hide the cloudy pixels
2. Combine each summer into one image using the median
3. Classify land and water with a water index (green vs. shortwave infrared)
4. Find pixels that were land in 2013 and water in the later year
5. Divide the flooded area by the shoreline length

A year is skipped if less than 90% of the study area was visible.

The code is in [`explore/first_look.py`](explore/first_look.py). The original Earth Engine version is in [`explore/first-look.js`](explore/first-look.js).

## A bug I hit

My first map showed a huge red block in the middle of the lake, as if deep water had been dry land in 2013.

I checked a pixel there. Its green value was 0.021 and its infrared value was 0.029. Both are close to zero, but my water index only compares the two, so the slightly higher infrared made it look like land.

I fixed it by adding a second check: a pixel only counts as land in 2013 if its infrared value is above 0.05. The block disappeared and the shoreline stayed.

## Next steps

- Add Landsat 5 and 7 to go back to 1984
- Sub-pixel waterline detection
- Compare against published measurements
- Public map with a year slider