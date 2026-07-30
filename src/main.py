from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from enum import Enum
import joblib
import pandas as pd
import numpy as np

app = FastAPI(title="Used Car Price Predictor API")

model = joblib.load("car_price_model.pkl")
model_columns = joblib.load("model_columns.pkl")
common_brands = joblib.load("common_brands.pkl")


class FuelType(str, Enum):
    gasoline = "Gasoline"
    hybrid = "Hybrid"
    electric = "Electric"
    diesel = "Diesel"
    e85_flex_fuel = "E85 Flex Fuel"
    plug_in_hybrid = "Plug-In Hybrid"
    unknown = "Unknown"


class TransmissionType(str, Enum):
    automatic = "Automatic"
    manual = "Manual"
    cvt = "CVT"
    other_unknown = "Other/Unknown"


class AccidentStatus(str, Enum):
    none_reported = "None reported"
    at_least_one = "At least 1 accident or damage reported"
    unknown = "Unknown"


class CleanTitle(str, Enum):
    yes = "Yes"
    no = "No"


class CarFeatures(BaseModel):
    brand: str
    milage: int
    car_age: int
    horsepower: float
    engine_liters: float
    cylinders: float
    fuel_type_clean: FuelType
    transmission_clean: TransmissionType
    accident_clean: AccidentStatus
    clean_title_clean: CleanTitle

@app.get("/")
def read_root():
    return RedirectResponse(url="/docs")


@app.post("/predict")
def predict_price(car: CarFeatures):
    # Step 1: turn the incoming request into a one-row DataFrame
    input_df = pd.DataFrame([car.dict()])

    # Step 2: replicate the exact same "missing" flags we computed during training.
    # Since the user is explicitly telling us these values, we assume they're not missing.
    input_df['horsepower_missing'] = 0
    input_df['engine_liters_missing'] = 0
    input_df['cylinders_missing'] = 0

    # Step 3: replicate the brand grouping logic from training
    input_df['brand_grouped'] = input_df['brand'].apply(
        lambda b: b if b in common_brands else 'Other'
    )
    input_df = input_df.drop(columns=['brand'])

    # Step 4: one-hot encode, exactly like training
    categorical_cols = ['brand_grouped', 'fuel_type_clean', 'transmission_clean',
                         'accident_clean', 'clean_title_clean']
    input_encoded = pd.get_dummies(input_df, columns=categorical_cols)

    # Step 5: align columns to match EXACTLY what the model expects (fill missing with 0)
    input_encoded = input_encoded.reindex(columns=model_columns, fill_value=0)

    # Step 6: predict (model outputs log(price), so we convert back to real dollars)
    log_price_pred = model.predict(input_encoded)[0]
    price_pred = float(np.expm1(log_price_pred))

    return {
        "predicted_price": round(price_pred, 2)
    }