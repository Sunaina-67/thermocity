# Thermocity 🌡️

Thermocity is a Data-Driven Urban Analytics Platform designed to map, predict, and analyze Urban Heat Islands (UHI) across multiple cities in India. By leveraging machine learning, real-time weather data, and satellite imagery, Thermocity provides actionable insights and forecasts for urban planners and researchers.

## Features ✨

*   **Interactive Streamlit Dashboard**: A sleek, dark-themed, glassmorphic UI providing a highly visual experience.
*   **Machine Learning Forecasting**: Predicts future land surface temperatures (LST) and concrete indices (NDBI) using Random Forest regression based on historical satellite data.
*   **Historical Trend Analysis**: A dynamic time-series line chart highlighting historical, current, and forecasted temperature trends.
*   **Google Earth Engine (GEE) Integration**: Fetches real historical Landsat 8 satellite data to evaluate thermal (LST), greenery (NDVI), and built-up indices (NDBI).
*   **Spatial Heat & Mitigation Map**: An interactive Folium map rendering multi-layered heat maps and actionable mitigation zones (e.g., where to plant trees, install green roofs, or use reflective pavement).
*   **User Authentication System**: Secure user signup and login handled via a Flask backend and SQLite database.
*   **Live Weather Integration**: Uses the Open-Meteo API to pull the most current baseline temperatures for highly accurate analysis.

## Tech Stack 🛠️

*   **Frontend**: Streamlit, Altair (Charting), Folium (Mapping), Pandas
*   **Backend**: Flask, Flask-CORS, SQLAlchemy (SQLite database)
*   **Machine Learning**: Scikit-Learn (RandomForestRegressor), Joblib
*   **Geospatial & APIs**: Google Earth Engine API, Open-Meteo API

## Installation & Setup 🚀

### 1. Clone the repository
Ensure you have the project files downloaded.

### 2. Set up the Backend (Flask API)
Navigate to the `backend` directory and install the required dependencies.

```bash
cd backend
pip install flask flask-cors pandas scikit-learn numpy earthengine-api
```

*Note: You must have a valid `gee_key.json` (Google Earth Engine Service Account key) in the `backend` directory to authenticate satellite requests.*

Run the Flask server:
```bash
python app.py
```
The backend API will start on `http://localhost:5000`.

### 3. Set up the Frontend (Streamlit)
Open a new terminal window, navigate to the `frontend` directory, and install dependencies.

```bash
cd frontend
pip install streamlit requests folium streamlit-folium pandas altair
```

Run the Streamlit application:
```bash
streamlit run app.py
```
The web dashboard will automatically open in your default browser.

## Project Structure 📁

```text
SunainaM/
│
├── backend/
│   ├── app.py                # Main Flask API and endpoints
│   ├── db_config.py          # SQLAlchemy SQLite database setup
│   ├── gis_pipeline.py       # Google Earth Engine data fetching
│   ├── ml_engine.py          # Scikit-learn Random Forest model training & inference
│   └── instance/             # Contains the SQLite database file
│
├── frontend/
│   ├── app.py                # Streamlit Dashboard UI
│   ├── index.html            # Landing page (optional/standalone)
│   └── .streamlit/           # Streamlit specific configurations
│
└── README.md                 # Project documentation
```

## Usage 💡

1.  **Sign Up / Log In**: Create an account on the welcome screen.
2.  **Select Location**: Choose a State and specific Area from the sidebar.
3.  **Run ML Analysis**: Select a target forecast year (e.g., 2030) and click 'Run ML Analysis'. The system will query the database, pull real-time weather, and execute the ML simulation.
4.  **View Results**: Analyze the current vs. predicted surface temperature, concrete index status, and view the interactive map layers showing thermal hotspots and mitigation zones.
5.  **View Trends**: Navigate to the 'View Chart' page from the sidebar to observe a detailed continuous line chart of historical and projected temperature trends for the region.
