# Used Car Price Predictor

An end-to-end machine learning project that predicts used car prices from listing details (mileage, age, horsepower, brand, and more), served through a REST API and deployed live on the cloud.

**Live demo:** [used-car-price-predictor-a71t.onrender.com](https://used-car-price-predictor-a71t.onrender.com)


---

## Overview

This project covers the full ML lifecycle: cleaning a messy, real-world dataset, exploring it, engineering features, training and tuning a model, and deploying it as a live, publicly usable API.

**Dataset:** [Used Car Price Prediction Dataset](https://www.kaggle.com/datasets/taeefnajib/used-car-price-prediction-dataset) (Kaggle) — 4,009 real used car listings.

## Results

| Model | R² | MAPE | MAE ($) |
|---|---|---|---|
| Baseline (predict mean) | — | — | $32,882 |
| Linear Regression | 0.772 | 27.2% | $18,891 |
| **Random Forest (tuned)** | **0.818** | **22.6%** | **$16,436** |

The final model explains ~82% of price variation and is typically within ~23% of the true price — reasonable given the model has no access to trim details, condition photos, or regional demand, which real appraisal tools use.

## Key findings from EDA

**Mileage vs. price** — the single strongest predictor; price drops steeply at low mileage, then levels off.

![Price vs Mileage](reports/price_vs_mileage.png)

**Car age vs. price** — similar declining pattern, though rare/collectible cars (20+ years old) break this trend entirely.

![Price vs Car Age](reports/price_vs_age.png)

**Feature importance** — mileage, horsepower, and car age together account for ~88% of the model's decisions; brand (especially Porsche) is a secondary but real factor.

![Feature Importance](reports/feature_importance.png)

## Key technical decisions

- **Log-transformed the target price** — raw prices were heavily right-skewed (a few $500k-$3M exotic cars among mostly $10k-$50k listings). Training on `log(price)` handled this far better than raw dollars.
- **Recovered "missing" data rather than dropping it** — e.g., all-electric cars (Tesla, Rivian, Lucid) had no listed `fuel_type`; this was inferred from the `engine` text description rather than treated as missing.
- **Extracted structured features from free text** — horsepower, engine displacement, and cylinder count were parsed out of a messy `engine` string column using regex.
- **Split before encoding** — categorical encoding and rare-category grouping were computed only on the training set, then applied identically to the test set, to avoid data leakage.
- **Chose Random Forest over Linear Regression** — EDA showed clearly curved (non-linear) relationships between price and mileage/age, which tree-based models capture natively.

## Tech stack

- **Data & modeling:** pandas, numpy, scikit-learn
- **API:** FastAPI, Pydantic, uvicorn
- **Deployment:** Docker, Render

## Project structure

```
used-car-price-predictor/
├── data/                  # raw + cleaned datasets
├── notebooks/
│   └── 01_eda.ipynb       # cleaning, EDA, feature engineering, model training
├── reports/               # exported charts
├── src/
│   ├── main.py            # FastAPI application
│   ├── car_price_model.pkl
│   ├── model_columns.pkl
│   └── common_brands.pkl
├── Dockerfile
├── requirements.txt
└── README.md
```
## Running locally

```bash
# clone and set up environment
git clone https://github.com/YOUR-USERNAME/used-car-price-predictor.git
cd used-car-price-predictor
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt

# run the API
cd src
uvicorn main:app --reload
```

Then visit `http://127.0.0.1:8000/docs` for interactive API documentation.

**Or with Docker:**

```bash
docker build -t used-car-price-predictor .
docker run -p 8000:8000 used-car-price-predictor
```
