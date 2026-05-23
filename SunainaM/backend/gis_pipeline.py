"""
GIS Pipeline utilizing Google Earth Engine (GEE).
This connects to Earth Engine, fetches Landsat 8/9 imagery,
and dynamically extracts LST, NDVI, and NDBI.
"""
import ee
import json
import os
import pandas as pd
import datetime

# Initialize GEE with a valid service account
def initialize_gee(credentials_path='gee_key.json'):
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        full_path = os.path.join(base_dir, credentials_path)
        
        with open(full_path, 'r') as f:
            key_data = json.load(f)
            
        credentials = ee.ServiceAccountCredentials(key_data['client_email'], full_path)
        ee.Initialize(credentials)
        print("GEE Initialized Successfully.")
    except Exception as e:
        print(f"GEE Initialization failed: {e}")
        raise e

def fetch_historical_thermal_data(lat, lon, start_year, end_year):
    """
    Downloads real historical remote sensing data from Landsat 8.
    Extracts median NDVI, NDBI, and LST for the specified location across multiple years.
    """
    data = []
    # Use a 500-meter buffer to capture the neighborhood average, not just a single pixel
    poi = ee.Geometry.Point([lon, lat]).buffer(500)
    
    # Landsat 8 Collection 2 Tier 1 Level 2
    l8 = ee.ImageCollection("LANDSAT/LC08/C02/T1_L2")
    
    def apply_scale_factors(image):
        optical_bands = image.select('SR_B.').multiply(0.0000275).add(-0.2)
        thermal_bands = image.select('ST_B.*').multiply(0.00341802).add(149.0)
        return image.addBands(optical_bands, None, True).addBands(thermal_bands, None, True)

    for year in range(start_year, end_year + 1):
        try:
            # Filter by year and location
            start_date = f'{year}-01-01'
            end_date = f'{year}-12-31'
            
            dataset = l8.filterBounds(poi).filterDate(start_date, end_date)
            
            # If no imagery for this year/location, skip
            if dataset.size().getInfo() == 0:
                continue
                
            scaled_dataset = dataset.map(apply_scale_factors)
            
            # Median composite for the year reduces clouds
            median_img = scaled_dataset.median()
            
            # Calculate Indices
            # NDVI = (NIR - Red) / (NIR + Red) -> SR_B5, SR_B4
            ndvi_img = median_img.normalizedDifference(['SR_B5', 'SR_B4']).rename('NDVI')
            
            # NDBI = (SWIR1 - NIR) / (SWIR1 + NIR) -> SR_B6, SR_B5
            ndbi_img = median_img.normalizedDifference(['SR_B6', 'SR_B5']).rename('NDBI')
            
            # LST = Thermal Band (ST_B10) converted to Celsius
            lst_img = median_img.select('ST_B10').subtract(273.15).rename('LST')
            
            # Combine into single image
            combined = ee.Image.cat([ndvi_img, ndbi_img, lst_img])
            
            # Extract values at point
            values = combined.reduceRegion(
                reducer=ee.Reducer.mean(),
                geometry=poi,
                scale=30,
                maxPixels=1e9
            ).getInfo()
            
            # Ensure valid data
            if values.get('NDVI') is not None and values.get('NDBI') is not None and values.get('LST') is not None:
                data.append({
                    "year": year,
                    "ndvi": float(values['NDVI']),
                    "ndbi": float(values['NDBI']),
                    "lst": float(values['LST'])
                })
        except Exception as e:
            print(f"Error processing year {year}: {e}")
            
    return data
