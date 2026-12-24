import matplotlib.pyplot as plt
import ee

ee.Initialize(project="shoreline-tracker")

holland = ee.Geometry.Point([-86.21, 42.80])


def mask_clouds(img):
    """Hide pixels that Landsat flagged as cloud, haze or shadow."""
    clear = img.select("QA_PIXEL").bitwiseAnd(0b11111).eq(0)
    return img.updateMask(clear)


def load(satellite, green, swir, year):
    """One satellite's clear summer images, with bands renamed."""
    return (
        ee.ImageCollection(f"LANDSAT/{satellite}/C02/T1_L2")
        .filterBounds(holland)
        .filterDate(f"{year}-06-01", f"{year}-09-30")
        .filter(ee.Filter.lt("CLOUD_COVER", 80))
        .map(mask_clouds)
        .select([green, swir], ["green", "swir"])
    )


def get_image(year):
    """Median of the clear summer pixels from every usable satellite."""
    images = load("LC08", "SR_B3", "SR_B6", year).merge(
        load("LT05", "SR_B2", "SR_B5", year)
    )
    # Landsat 7's orbit drifted after early 2017
    if year <= 2016:
        images = images.merge(load("LE07", "SR_B2", "SR_B5", year))
    return images.median().multiply(0.0000275).add(-0.2)


def water_index(img):
    """Above 0 means water, below 0 means land."""
    return img.max(0.0001).normalizedDifference(["green", "swir"])


def is_land(img):
    """Land has a negative water index and is bright in infrared."""
    # Without the infrared check, deep water can look like land
    return water_index(img).lt(0).And(img.select("swir").gt(0.05))


img_2013 = get_image(2013)
land_2013 = is_land(img_2013)
water_2013 = water_index(img_2013).gt(0)

# Land in 2013 also has to be bright in infrared, or deep water sneaks in
land_2013 = water_index(img_2013).lt(0).And(img_2013.select("swir").gt(0.05))

strip = ee.Geometry.Rectangle([-86.220, 42.785, -86.207, 42.845])
coast_length = ee.Geometry.LineString([[-86.21, 42.785], [-86.21, 42.845]]).length()


def measure(year):
    """Average net retreat in meters from 2013 to the given year."""
    img = get_image(year)
    flooded = land_2013.And(water_index(img).gt(0))
    gained = water_2013.And(is_land(img))
    area = ee.Number(
        flooded.subtract(gained).multiply(ee.Image.pixelArea())
        .rename("area")
        .reduceRegion(reducer=ee.Reducer.sum(), geometry=strip, scale=30)
        .get("area")
    )
    return area.divide(coast_length).getInfo()


def coverage(year):
    """Percent of the study strip with at least one clear pixel."""
    seen = get_image(year).select("green").mask().rename("seen")
    share = seen.reduceRegion(
        reducer=ee.Reducer.mean(), geometry=strip, scale=30
    ).get("seen")
    return ee.Number(share).multiply(100).getInfo()
    



years = []
retreats = []

for year in range(1984, 2026):
    seen = coverage(year)
    years.append(year)
    if seen < 95:
        print(f"{year}: not enough data, only saw {seen:.1f}%")
        retreats.append(None)
    else:
        retreat = measure(year)
        print(f"{year}: {retreat:.1f} m, saw {seen:.1f}%")
        retreats.append(retreat)

fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(years, retreats, marker="o", markersize=4, color="#1f5f8b", linewidth=2)
ax.set_title("How far inland the waterline was near Holland, MI, compared with 2013", loc="left")
ax.set_ylabel("Average retreat (m)")
ax.set_xticks(range(1985, 2026, 5))
ax.set_ylim(0, 65)
ax.spines[["top", "right"]].set_visible(False)
for year in [1986, 1997, 2020]:
    ax.annotate(str(year), (year, retreats[years.index(year)] + 2), ha="center")
fig.savefig("images/retreat-by-year.png", dpi=200, bbox_inches="tight")