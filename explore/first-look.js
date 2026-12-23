var holland = ee.Geometry.Point([-86.21, 42.80]);
Map.centerObject(holland, 13);

function getImage(year) {
  return ee.ImageCollection('LANDSAT/LC08/C02/T1_L2')
    .filterBounds(holland)
    .filterDate(year + '-06-01', year + '-09-30')
    .filter(ee.Filter.lt('CLOUD_COVER', 10))
    .sort('CLOUD_COVER')
    .first()
    .select(['SR_B4', 'SR_B3', 'SR_B2', 'SR_B6'])
    .multiply(0.0000275).add(-0.2);
}

var vis = {bands: ['SR_B4', 'SR_B3', 'SR_B2'], min: 0, max: 0.3};
Map.addLayer(getImage(2013), vis, '2013');
Map.addLayer(getImage(2020), vis, '2020');

function waterIndex(img) {
  return img.max(0.0001).normalizedDifference(['SR_B3', 'SR_B6']);
}

var w2013 = waterIndex(getImage(2013));
var w2020 = waterIndex(getImage(2020));

var bright2013 = getImage(2013).select('SR_B6').gt(0.05);
var flooded = w2013.lt(0).and(bright2013).and(w2020.gt(0));
Map.addLayer(flooded.selfMask(), {palette: ['red']}, 'Land 2013, water 2020');

var strip = ee.Geometry.Rectangle([-86.220, 42.785, -86.207, 42.845]);
Map.addLayer(strip, {color: 'yellow'}, 'Study strip', true, 0.3);

var area = ee.Number(
  flooded.multiply(ee.Image.pixelArea()).rename('area')
    .reduceRegion({
      reducer: ee.Reducer.sum(),
      geometry: strip,
      scale: 30
    }).get('area')
);

var coastLength = ee.Geometry.LineString(
  [[-86.21, 42.785], [-86.21, 42.845]]
).length();

print('Flooded area (m²)', area);
print('Coast length (m)', coastLength);
print('Average retreat (m)', area.divide(coastLength));