"""
Machine Learning Engine utilizing Scikit-Learn.
Trains a model (Random Forest / XGBoost) to predict LST (Land Surface Temperature)
based on geographic location and urban indices (NDBI).
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
import joblib
import os
import datetime

MODEL_PATH = 'rf_lst_model.pkl'

def train_model(historical_data_df):
    """
    Trains the RF model using historical spatial tabular data.
    X: NDVI (Vegetation), NDBI (Concrete/Built-up)
    Y: LST (Land Surface Temp)
    """
    if historical_data_df.empty:
        raise ValueError("No historical data to train on.")
        
    X = historical_data_df[['ndvi', 'ndbi']]
    y = historical_data_df['lst']
    
    # Initialize Random Forest to capture non-linear concrete-temperature relationships
    rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
    rf_model.fit(X, y)
    
    # Serialize model
    joblib.dump(rf_model, MODEL_PATH)
    print("Model trained and saved successfully.")
    return rf_model

def load_or_train_model(historical_data_df=None):
    if os.path.exists(MODEL_PATH):
        return joblib.load(MODEL_PATH)
    elif historical_data_df is not None:
        return train_model(historical_data_df)
    else:
        # Dummy mock model if no data
        return None

def predict_future_temperature(predict_year, current_ndbi, current_ndvi, model=None):
    """
    Simulates urban expansion by manually increasing the NDBI 
    and then predicts the output temperature for the given year.
    """
    if model is None:
        model = load_or_train_model()
    
    # Extremely basic built-up expansion simulation (0.015 increase per year)
    current_year = datetime.datetime.now().year
    years_ahead = max(0, predict_year - current_year)
    simulated_ndbi = current_ndbi + (years_ahead * 0.015) 
    simulated_ndvi = max(0.01, current_ndvi - (years_ahead * 0.005)) # Greenery loss
    
    if model is None:
        # Fallback dummy linear calculation
        base_temp = 32.0 + (years_ahead * 0.1)
        predicted_lst = base_temp + (simulated_ndbi * 12.0) - (simulated_ndvi * 10.0)
    else:
        # Run actual RF Inference
        X_pred = pd.DataFrame({'ndvi': [simulated_ndvi], 'ndbi': [simulated_ndbi]})
        predicted_lst = model.predict(X_pred)[0]
    
    return float(predicted_lst), simulated_ndbi, simulated_ndvi
