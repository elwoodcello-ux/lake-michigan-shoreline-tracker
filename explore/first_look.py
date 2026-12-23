import ee

ee.Initialize(project="shoreline-tracker")

holland = ee.Geometry.Point([-86.21, 42.80])


def get_image(year):
    """Least cloudy summer Landsat 8 image for one year."""
    return (
        ee.ImageCollection("LANDSAT/LC08/C02/T1_L2")
        .filterBounds(holland)
        .filterDate(f"{year}-06-01", f"{year}-09-30")
        .filter(ee.Filter.lt("CLOUD_COVER", 10))
        .sort("CLOUD_COVER")
        .first()
        .select(["SR_B4", "SR_B3", "SR_B2", "SR_B6"])
        .multiply(0.0000275)
        .add(-0.2)
    )


def water_index(img):
    """Above 0 means water, below 0 means land."""
    return img.max(0.0001).normalizedDifference(["SR_B3", "SR_B6"])


img_2013 = get_image(2013)
img_2020 = get_image(2020)

# Land in 2013 also has to be bright in infrared, or deep water sneaks in
land_2013 = water_index(img_2013).lt(0).And(img_2013.select("SR_B6").gt(0.05))
water_2020 = water_index(img_2020).gt(0)
flooded = land_2013.And(water_2020)

strip = ee.Geometry.Rectangle([-86.220, 42.785, -86.207, 42.845])
area = ee.Number(
    flooded.multiply(ee.Image.pixelArea())
    .rename("area")
    .reduceRegion(reducer=ee.Reducer.sum(), geometry=strip, scale=30)
    .get("area")
)
coast_length = ee.Geometry.LineString([[-86.21, 42.785], [-86.21, 42.845]]).length()
retreat = area.divide(coast_length)

print(f"Flooded area:    {area.getInfo():,.1f} m²")
print(f"Coast length:    {coast_length.getInfo():,.1f} m")
print(f"Average retreat: {retreat.getInfo():.1f} m")