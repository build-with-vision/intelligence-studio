import requests
import os
import json
import time
import logging
import calendar
import pandas as pd
import geopandas as gpd
import numpy as np
from sklearn.neighbors import BallTree
from io import StringIO

# ==========================================================
# [1] CONFIGURATION
# ==========================================================
CONFIG = {
    "MIN_MAG": 2.0,
    "YEARS": range(2000, 2026),
    "VOLCANO_CUTOFF_KM": 100,
    "RETRIES": 5,
    "BACKOFF": 3,
    "OUTPUT_DIR": os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
}

URLS = {
    "USGS": "https://earthquake.usgs.gov/fdsnws/event/1/query",
    "PLATES": "https://raw.githubusercontent.com/fraxen/tectonicplates/master/GeoJSON/PB2002_plates.json",
    "NOAA_EQ": "https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/earthquakes",
    "NOAA_VOLC": "https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/volcanoes"
}

os.makedirs(CONFIG["OUTPUT_DIR"], exist_ok=True)
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

# ==========================================================
# [2] HELPER FUNCTIONS
# ==========================================================
def safe_api_call(url):
    """
    Makes a safe API call with retry logic.
    Returns the response object if successful, otherwise None.
    """
    for attempt in range(CONFIG["RETRIES"]):
        try:
            r = requests.get(url, timeout=60)
            if r.status_code in [200, 400]:
                return r
            time.sleep(CONFIG["BACKOFF"] * (attempt + 1))
        except Exception as e:
            logging.warning(f"Attempt {attempt + 1} failed: {e}")
            time.sleep(CONFIG["BACKOFF"] * (attempt + 1))
    return None

def get_monthly_usgs_data(year, month):
    """
    Downloads one month of USGS earthquake data using the correct last day of month.
    """
    last_day = calendar.monthrange(year, month)[1]
    url = (
        f"{URLS['USGS']}?format=csv"
        f"&starttime={year}-{month:02d}-01"
        f"&endtime={year}-{month:02d}-{last_day}"
        f"&minmagnitude={CONFIG['MIN_MAG']}"
    )

    r = safe_api_call(url)
    if r and r.status_code == 200:
        df = pd.read_csv(StringIO(r.text))
        if "time" in df.columns:
            df["time"] = pd.to_datetime(df["time"], errors="coerce").dt.tz_localize(None)
        return df

    return pd.DataFrame()

# ==========================================================
# [3] DOWNLOAD & WRITE RAW DATA
# ==========================================================
def download_and_write_all():
    """
    Downloads raw datasets and writes them locally.
    Returns:
        usgs_final: final USGS earthquake dataframe
        volc_df: volcano dataframe
        plates_path: local path to tectonic plates GeoJSON
    """
    logging.info("📥 Downloading Dataset 1: USGS Earthquakes...")
    all_usgs = []
    chunks = [("01-01", "04-30"), ("05-01", "08-31"), ("09-01", "12-31")]

    for year in CONFIG["YEARS"]:
        for start, end in chunks:
            path = f"{CONFIG['OUTPUT_DIR']}/raw_usgs_{year}_{start}.csv"

            # Reuse local cached file if it exists
            if os.path.exists(path):
                cached_df = pd.read_csv(path)
                if "time" in cached_df.columns:
                    cached_df["time"] = pd.to_datetime(cached_df["time"], errors="coerce").dt.tz_localize(None)
                all_usgs.append(cached_df)
                continue

            url = (
                f"{URLS['USGS']}?format=csv"
                f"&starttime={year}-{start}"
                f"&endtime={year}-{end}"
                f"&minmagnitude={CONFIG['MIN_MAG']}"
            )
            r = safe_api_call(url)

            # If chunk request fails with 400, fall back to monthly extraction
            if r and r.status_code == 400:
                logging.warning(f"Chunk failed for {year} {start} to {end}. Falling back to monthly download.")
                start_month = int(start.split("-")[0])
                end_month = int(end.split("-")[0])

                monthly_frames = []
                for month in range(start_month, end_month + 1):
                    month_df = get_monthly_usgs_data(year, month)
                    if not month_df.empty:
                        monthly_frames.append(month_df)

                if monthly_frames:
                    fallback_df = pd.concat(monthly_frames, ignore_index=True)
                    fallback_df.to_csv(path, index=False)
                    all_usgs.append(fallback_df)

            elif r and r.status_code == 200:
                df = pd.read_csv(StringIO(r.text))
                if "time" in df.columns:
                    df["time"] = pd.to_datetime(df["time"], errors="coerce").dt.tz_localize(None)
                df.to_csv(path, index=False)
                all_usgs.append(df)

    if not all_usgs:
        raise ValueError("No USGS earthquake data could be downloaded.")

    usgs_final = pd.concat(all_usgs, ignore_index=True).drop_duplicates(subset="id")
    usgs_final.to_csv(f"{CONFIG['OUTPUT_DIR']}/dataset1_usgs.csv", index=False)

    logging.info("Downloading Dataset 2: Tectonic Plates GeoJSON...")
    plates_path = f"{CONFIG['OUTPUT_DIR']}/dataset2_plates.json"
    if not os.path.exists(plates_path):
        r = requests.get(URLS["PLATES"], timeout=60)
        r.raise_for_status()
        with open(plates_path, "w") as f:
            json.dump(r.json(), f)

    logging.info("Downloading Dataset 3: NOAA Significant Earthquakes...")
    noaa_path = f"{CONFIG['OUTPUT_DIR']}/dataset3_noaa_significant.csv"
    if not os.path.exists(noaa_path):
        all_noaa = []
        for year in CONFIG["YEARS"]:
            r = safe_api_call(f"{URLS['NOAA_EQ']}?minYear={year}&maxYear={year}")
            if r and r.status_code == 200:
                all_noaa.extend(r.json().get("items", []))
        pd.DataFrame(all_noaa).to_csv(noaa_path, index=False)

    logging.info("Downloading Dataset 4: NOAA Volcanoes...")
    volc_path = f"{CONFIG['OUTPUT_DIR']}/dataset4_volcanoes.csv"
    if not os.path.exists(volc_path):
        all_volcanoes = []
        for page in range(1, 10):
            r = safe_api_call(f"{URLS['NOAA_VOLC']}?maxResults=500&page={page}")
            if r and r.status_code == 200:
                items = r.json().get("items", [])
                if not items:
                    break
                all_volcanoes.extend(items)
        pd.DataFrame(all_volcanoes).to_csv(volc_path, index=False)

    volc_df = pd.read_csv(volc_path)

    return usgs_final, volc_df, plates_path

# ==========================================================
# [4] PROCESS & ENRICH
# ==========================================================
def process_and_enrich(df, v_df, plates_path):
    """
    Enriches earthquake data with:
    - tectonic plate name
    - distance to nearest plate boundary
    - depth-adjusted distance to nearest volcano
    - simplified magnitude target classes
    """
    logging.info("✨ Processing the data...")

    # Drop rows missing essential geospatial fields
    df = df.dropna(subset=["latitude", "longitude", "depth", "mag"]).copy()
    v_clean = v_df.dropna(subset=["latitude", "longitude"]).copy()

    # Read plate geometries
    plates_gdf = gpd.read_file(plates_path)

    # Earthquake GeoDataFrame
    eq_gdf = gpd.GeoDataFrame(
        df,
        geometry=gpd.points_from_xy(df["longitude"], df["latitude"]),
        crs="EPSG:4326"
    )

    # Spatial join for plate names
    joined = gpd.sjoin(
        eq_gdf,
        plates_gdf[["PlateName", "geometry"]],
        how="left",
        predicate="within"
    )
    df["plate_name"] = joined["PlateName"].fillna("Unknown").values

    # Distance to plate boundary
    logging.info("Calculating fault-boundary distances...")
    plate_boundaries = plates_gdf.to_crs(epsg=3857).boundary.union_all()
    eq_projected = eq_gdf.to_crs(epsg=3857)
    df["dist_to_fault_km"] = (eq_projected.distance(plate_boundaries) / 1000).astype(np.float32)

    # Nearest volcano search on surface, then depth-adjusted distance
    logging.info("Calculating nearest volcano distances...")
    volcano_coords = np.deg2rad(v_clean[["latitude", "longitude"]].values)
    eq_coords = np.deg2rad(df[["latitude", "longitude"]].values)

    tree = BallTree(volcano_coords, metric="haversine")
    dist, _ = tree.query(eq_coords, k=1)

    surface_km = dist.flatten() * 6371.0
    df["dist_to_volcano_km"] = np.sqrt(surface_km**2 + df["depth"].fillna(0)**2).astype(np.float32)

    # Keep only geologically meaningful nearby volcano distances
    df.loc[df["dist_to_volcano_km"] > CONFIG["VOLCANO_CUTOFF_KM"], "dist_to_volcano_km"] = np.nan

    return df

# ==========================================================
# [5] VISIBLE QUALITY REPORT
# ==========================================================
def deep_validation(df):
    """
    Generates a visible deep data quality report and saves final dataset.
    """
    print("\n" + "=" * 50)
    print("DEEP DATA QUALITY REPORT")
    print("=" * 50)

    print(f"Final Dataset Size: {df.shape[0]:,} rows")

    print("\nNULL VALUE ANALYSIS (Top 5):")
    print((df.isnull().mean() * 100).sort_values(ascending=False).head(5))

    print("\nGEOLOGICAL SANITY:")
    print(f"- Impossible Depths (< -5km): {len(df[df['depth'] < -5])}")
    print(f"- Extreme Magnitudes (> 9.5): {len(df[df['mag'] > 9.5])}")

    print("\nINTERPRETATION NOTES:")
    print(
        f"- 'dist_to_volcano_km' contains many nulls by design because distances above "
        f"{CONFIG['VOLCANO_CUTOFF_KM']} km were set to NaN to retain only geologically meaningful proximity."
    )

    final_path = f"{CONFIG['OUTPUT_DIR']}/global_earthquake_seismic_geological_features.csv"
    df.to_csv(final_path, index=False)

    print(f"\nFINAL DATASET SAVED: {final_path}")
    print("=" * 50)

# ==========================================================
# [6] MAIN PIPELINE
# ==========================================================
def main():
    try:
        # 1. Download raw data
        usgs_df, volc_df, plates_path = download_and_write_all()

        # 2. Process and enrich
        final_df = process_and_enrich(usgs_df, volc_df, plates_path)

        # 3. Validate and save
        deep_validation(final_df)

    except Exception as e:
        logging.critical(f"Pipeline crashed: {e}")

if __name__ == "__main__":
    main()