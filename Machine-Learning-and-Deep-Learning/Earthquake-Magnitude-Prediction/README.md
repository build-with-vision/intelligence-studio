# Earthquake Magnitude Prediction with Magnitude-Weighted Learning

Predicts earthquake magnitude from seismic, spatio-temporal and geological features, and tests whether **magnitude-weighted learning** improves prediction of rare, high-impact events.

## Research question

How accurately can earthquake magnitude be predicted using seismic, spatio-temporal and geological features, and does prioritising high-impact events through magnitude-weighted learning improve prediction where it matters most?

## Data

| Source | Description |
|--------|-------------|
| [USGS Earthquake Catalog](https://earthquake.usgs.gov/fdsnws/event/1/) | Global earthquakes, 2000–2025, magnitude ≥ 2.0 |
| [NOAA Significant Earthquakes](https://www.ngdc.noaa.gov/hazel/view/hazards/earthquake/search) | High-impact historic events with casualty and damage data |
| [Tectonic plate boundaries](https://github.com/fraxen/tectonicplates) | Plate names and distance-to-boundary features |
| [NOAA Volcano Locations](https://www.ngdc.noaa.gov/hazel/view/hazards/volcano/loc-search) | Distance to the nearest volcano (within 100 km) |

`scripts/data_extraction.py` downloads these sources and integrates them into one feature-enriched dataset.

## Methods

- **Feature engineering:** rolling temporal features (7-day and 30-day), energy features, seismic quality metrics, geological context
- **Leakage control:** chronological 70/15/15 train/validation/test split
- **Machine learning:** Decision Tree regressor (standard vs magnitude-weighted)
- **Deep learning:** Deep Feedforward Neural Network in PyTorch (standard vs magnitude-weighted)
- **Unsupervised exploration:** PCA and K-Means clustering of seismic activity features
- **Evaluation:** global R², MAE and RMSE, plus MAE and RMSE on high-magnitude events

## Project structure

```
Earthquake-Magnitude-Prediction/
├── data/
│   └── dataset3_noaa_significant.csv
├── notebooks/
│   └── earthquake_magnitude_prediction.ipynb
├── report/
│   └── earthquake_magnitude_prediction_report.pdf
├── scripts/
│   └── data_extraction.py
├── requirements.txt
└── README.md
```

## Report

`report/earthquake_magnitude_prediction_report.pdf` documents the data preparation, exploratory analysis, models, evaluation and discussion of findings.

## How to run

**1. Install dependencies**

```bash
pip install -r requirements.txt
```

**2. Generate the dataset** (the main dataset is large, so it is not stored in this repository)

```bash
python scripts/data_extraction.py
```

This downloads the raw data and writes the processed files to `data/`, including `global_earthquake_seismic_geological_features.csv`. It makes many API requests and can take a while. Downloaded chunks are cached, so an interrupted run can be resumed.

**3. Run the notebook**

Open `notebooks/earthquake_magnitude_prediction.ipynb` in Jupyter, JupyterLab, VS Code or Google Colab and run all cells from top to bottom. The notebook reads data from `../data/`. In Colab, upload the `data/` files and adjust `DATA_DIR` in the data-loading cell. A GPU speeds up the neural network.

## Tech stack

Python · pandas · NumPy · scikit-learn · PyTorch · GeoPandas · Matplotlib · Seaborn
