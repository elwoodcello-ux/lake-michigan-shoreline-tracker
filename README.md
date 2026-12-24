# Lake Michigan Shoreline Tracker

Measuring how the West Michigan shoreline has moved since 1984, using satellite imagery and Google Earth Engine.

**Status:** Working prototype, 1984 to 2025

## Why I'm building this

I grew up on this beach. In high school I was out there surfing almost every chance I got. Before that I spent my summers playing on the dunes and sailing on Lake Macatawa.

Then the water came up in 2019 and 2020. I watched the beach shrink until there was barely room to go on walks. The stairs down to a dock on Macatawa washed out, and a boat launch near downtown went underwater.

This project is my way of measuring what we lost, and seeing how satellite tracking could help protect the shoreline going forward.

## Results

![Line chart of average shoreline retreat near Holland, Michigan, by summer from 1984 to 2025, with peaks in 1986, 1997 and 2020](images/retreat-by-year.png)

This covers 6.7 km of shoreline north of Holland State Park. Every year is compared with 2013, when the lake was very low and the beach was wide.

The waterline was farthest inland in 1986, at about 57 m, with smaller peaks of about 49 m in 1997 and 48 m in 2020. In 2025 it was still about 24 m inland of where it was in 2013.

1995 is missing because clouds hid too much of the study area.

This map is from my first version, which used one image per year. Red pixels were land in 2013 and water in 2020, and the yellow box is the study area.

![Map with red pixels along the Holland shoreline that were land in 2013 and water in 2020](images/first-result.png)

These numbers measure where the waterline is, so they include flooding as well as erosion. Each Landsat pixel is 30 m wide, so I wouldn't read much into changes of 10 m or less.

## How it works

1. Take every summer image under 80% cloud cover from Landsat 5, 7 and 8, and hide the cloudy pixels
2. Combine each summer into one image using the median
3. Classify land and water with a water index (green vs. shortwave infrared)
4. Compare each year with 2013, counting land lost and subtracting land gained
5. Divide by the shoreline length

A year is skipped if less than 95% of the study area was visible. The beach is only about 5% of that area, so a bigger gap could hide all of it.

The code is in [`explore/first_look.py`](explore/first_look.py). My first version, in the Earth Engine Code Editor, is in [`explore/first-look.js`](explore/first-look.js).

## When more data made it worse

Adding Landsat 7 filled in 2015, but it also pushed 2021 to 2023 up by 5 to 7 m. I measured each satellite separately to find out why. They were about 1 m apart in 2019, and by 2023 they were 17 m apart.

Landsat 7 made its last orbit adjustment in early 2017 and drifted to earlier passes after that. I now only use it through 2016. The original Earth Engine version is in [`explore/first-look.js`](explore/first-look.js).

## A bug I hit

My first map showed a huge red block in the middle of the lake, as if deep water had been dry land in 2013.

I checked a pixel there. Its green value was 0.021 and its infrared value was 0.029. Both are close to zero, but my water index only compares the two, so the slightly higher infrared made it look like land.

I fixed it by adding a second check: a pixel only counts as land if its infrared value is above 0.05. The block disappeared and the shoreline stayed.

## Next steps

- Compare the results with recorded lake levels
- Sub-pixel waterline detection
- Compare against published measurements
- Public map with a year slider
