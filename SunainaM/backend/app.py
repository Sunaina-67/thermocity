from flask import Flask, request, jsonify
from flask_cors import CORS
from db_config import init_db, db, AreaData, TemperatureLog, User
from ml_engine import predict_future_temperature, train_model
from werkzeug.security import generate_password_hash, check_password_hash
import re
import pandas as pd
import random
import requests

app = Flask(__name__)
CORS(app)

# Initialize Database
init_db(app)

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username', '')
    password = data.get('password', '')
    
    if not username or not password:
        return jsonify({"success": False, "message": "Missing credentials"}), 400
        
    user = User.query.filter_by(username=username).first()
    if user and check_password_hash(user.password_hash, password):
        return jsonify({"success": True, "message": "Login successful"}), 200
        
    return jsonify({"success": False, "message": "Invalid username or password"}), 401

@app.route('/api/signup', methods=['POST'])
def signup():
    data = request.json
    username = data.get('username', '')
    password = data.get('password', '')
    email = data.get('email', '')
    phone = data.get('phone', '')
    
    if not username or not password or not email or not phone:
        return jsonify({"success": False, "message": "All fields are required"}), 400
        
    # Password rules: min 8 chars, at least 1 capital letter.
    if len(password) < 8 or not re.search(r'[A-Z]', password):
        return jsonify({"success": False, "message": "Password must be at least 8 characters long and contain at least one capital letter"}), 400
        
    if User.query.filter_by(username=username).first():
        return jsonify({"success": False, "message": "Username already taken"}), 400
        
    if User.query.filter_by(email=email).first():
        return jsonify({"success": False, "message": "Email already registered"}), 400
        
    if User.query.filter_by(phone=phone).first():
        return jsonify({"success": False, "message": "Phone number already registered"}), 400
        
    hashed_password = generate_password_hash(password)
    new_user = User(username=username, email=email, phone=phone, password_hash=hashed_password)
    
    try:
        db.session.add(new_user)
        db.session.commit()
        return jsonify({"success": True, "message": "Signup successful! You can now log in."}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "message": f"Database error: {str(e)}"}), 500

@app.route('/api/areas', methods=['GET'])
def get_areas():
    areas = AreaData.query.all()
    areas_list = [{"id": a.id, "name": a.name, "lat": a.lat, "lon": a.lon} for a in areas]
    return jsonify({"areas": areas_list}), 200

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    message = data.get("message", "").lower()
    current_temp = data.get("current_temp", 32.0)
    forecast_temp = data.get("forecast_temp", 32.0)
    forecast_year = data.get("forecast_year", 2030)
    area = data.get("area", "your selected area")
    
    response_msg = "I can help you calculate the cooling effect of mitigation strategies. Try asking 'what if we plant 20 trees' or 'add a green roof'."
    new_temp = current_temp
    
    # Check for date or temperature inquiries
    year_match = re.search(r'\b(20\d{2})\b', message)
    if "temperature" in message or "temp" in message or "hot" in message or year_match:
        if year_match:
            year = int(year_match.group(1))
            if year == forecast_year:
                response_msg = f"Based on our machine learning projection for {area}, the temperature in {year} is estimated to be {forecast_temp:.1f}°C."
                return jsonify({"reply": response_msg, "new_temp": current_temp}), 200
            elif year > 2024:
                # Approximate simple interpolation for other future years
                diff = forecast_temp - current_temp
                yrs_diff = forecast_year - 2024
                if yrs_diff == 0: yrs_diff = 1
                est = current_temp + (diff / yrs_diff) * (year - 2024)
                response_msg = f"While our exact forecast is for {forecast_year}, the interpolated temperature for {area} in {year} is approximately {est:.1f}°C."
                return jsonify({"reply": response_msg, "new_temp": current_temp}), 200
            else:
                response_msg = f"For historical data before 2024, please check the 'Historical & Predicted Trends' chart on the dashboard."
                return jsonify({"reply": response_msg, "new_temp": current_temp}), 200
        elif "current" in message or "now" in message:
            response_msg = f"The current baseline temperature for {area} is {current_temp:.1f}°C."
            return jsonify({"reply": response_msg, "new_temp": current_temp}), 200

    # Simple rule-based logic
    tree_match = re.search(r'(\d+)\s*(?:tree|tress|plant)', message)
    
    if "all" in message and re.search(r'(suggest|sugest|recom|mitig|advic|strat|starat|staterg)', message):
        reduction = 2.8
        new_temp = current_temp - reduction
        response_msg = f"If we aggressively implement all suggested mitigations (planting native trees, installing green roofs, and using reflective pavements) across {area}, we could see a cumulative temperature reduction of approximately {reduction}°C. This would bring the baseline temperature down to {new_temp:.1f}°C."
    elif tree_match:
        num_trees = int(tree_match.group(1))
        if num_trees < 1 or num_trees > 100:
            response_msg = "Please specify a number of trees between 1 and 100."
            new_temp = current_temp
        else:
            reduction = num_trees * 0.05
            new_temp = max(20.0, current_temp - reduction)
            response_msg = f"Planting {num_trees} trees would reduce the local land surface temperature by approximately {reduction:.2f}°C, resulting in a new temperature of {new_temp:.1f}°C."
    elif "green roof" in message or "greenroof" in message:
        reduction = 0.5
        new_temp = current_temp - reduction
        response_msg = f"Installing a green roof can act as insulation and reduce ambient temperature by around {reduction}°C, resulting in {new_temp:.1f}°C."
    elif "reflective pavement" in message or "pavement" in message:
        reduction = 0.8
        new_temp = current_temp - reduction
        response_msg = f"Using reflective pavements reduces solar absorption significantly, potentially lowering the temperature by {reduction}°C to {new_temp:.1f}°C."
        
    return jsonify({"reply": response_msg, "new_temp": round(new_temp, 1)}), 200


def get_suggestions(is_red_hot):
    if is_red_hot:
        return [
            "**Plant Native Trees:** Trees provide direct shade and release moisture through evapotranspiration, which naturally cools the surrounding air by several degrees, counteracting the heat absorbed by concrete.",
            "**Install Green Roofs:** Rooftop vegetation acts as insulation, drastically reducing the heat absorbed by building structures and preventing that heat from radiating back into the urban atmosphere at night.",
            "**Use Reflective Pavements:** Standard dark asphalt absorbs significant solar energy. Reflective or permeable pavements reflect sunlight, lowering surface temperatures and reducing the Urban Heat Island effect."
        ]
    else:
        return [
            "**Maintain Canopy Cover:** Existing trees are vital. Maintaining them ensures the vegetation index (NDVI) stays healthy and prevents local temperature spikes.",
            "**Monitor New Construction:** Ensure that any new infrastructure uses heat-mitigating materials so the built-up index (NDBI) doesn't overshadow the existing greenery."
        ]

def generate_actionable_zones(lat, lon, is_hot):
    zones = []
    heatmap_points = []
    ndvi_points = []
    ndbi_points = []
    
    if is_hot:
        # Generate multiple suggestions scattered across the selected area
        num_trees = random.randint(6, 10)
        num_roofs = random.randint(4, 7)
        num_pavements = random.randint(4, 7)
        
        for _ in range(num_trees):
            zones.append({"type": "tree", "lat": lat + random.uniform(-0.01, 0.01), "lon": lon + random.uniform(-0.01, 0.01), "desc": "Plant Native Trees"})
            
        for _ in range(num_roofs):
            zones.append({"type": "greenroof", "lat": lat + random.uniform(-0.01, 0.01), "lon": lon + random.uniform(-0.01, 0.01), "desc": "Install Green Roof"})
            
        for _ in range(num_pavements):
            zones.append({"type": "pavement", "lat": lat + random.uniform(-0.01, 0.01), "lon": lon + random.uniform(-0.01, 0.01), "desc": "Use Reflective Pavement"})
        
    # Generate spatial heatmap data points
    for _ in range(30):
        # Thermal Heat (Red)
        h_lat = lat + random.gauss(0, 0.004)
        h_lon = lon + random.gauss(0, 0.004)
        h_weight = random.uniform(0.6, 1.0) if is_hot else random.uniform(0.2, 0.5)
        heatmap_points.append([h_lat, h_lon, h_weight])
        
        # NDVI Greenness (Green)
        n_lat = lat + random.gauss(0, 0.005)
        n_lon = lon + random.gauss(0, 0.005)
        n_weight = random.uniform(0.1, 0.4) if is_hot else random.uniform(0.6, 1.0)
        ndvi_points.append([n_lat, n_lon, n_weight])
        
        # NDBI Concrete (Gray/Blue)
        c_lat = lat + random.gauss(0, 0.004)
        c_lon = lon + random.gauss(0, 0.004)
        c_weight = random.uniform(0.7, 1.0) if is_hot else random.uniform(0.2, 0.4)
        ndbi_points.append([c_lat, c_lon, c_weight])
            
    return zones, heatmap_points, ndvi_points, ndbi_points

@app.route('/api/predict', methods=['GET'])
def predict_temperature():
    area_name = request.args.get('area')
    import datetime
    from gis_pipeline import fetch_historical_thermal_data
    target_year = int(request.args.get('year', 2030))
    current_year = datetime.datetime.now().year
    
    if not area_name:
        return jsonify({"error": "Area parameter is required"}), 400
        
    area = AreaData.query.filter_by(name=area_name).first()
    if not area:
        lat = request.args.get('lat')
        lon = request.args.get('lon')
        if lat and lon:
            try:
                area = AreaData(name=area_name, lat=float(lat), lon=float(lon))
                db.session.add(area)
                db.session.commit()
            except Exception:
                db.session.rollback()
                area = AreaData.query.filter_by(name=area_name).first()
                if not area:
                    return jsonify({"error": "Failed to create area"}), 500
        else:
            return jsonify({"error": "Area not found in DB"}), 404
        
    start_year = current_year - 10
        
    try:
        # Fetch actual real-time temperature using Open-Meteo API for 'current' metrics
        weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={area.lat}&longitude={area.lon}&current_weather=true"
        weather_resp = requests.get(weather_url).json()
        curr_lst = weather_resp.get("current_weather", {}).get("temperature", 32.0)
        
        data_records = []
        logs = TemperatureLog.query.filter_by(area_id=area.id).order_by(TemperatureLog.year).all()
        if len(logs) > 0:
            print(f"Using cached historical data for {area.name}.")
            data_records = [{"year": log.year, "ndvi": log.ndvi, "ndbi": log.ndbi, "lst": log.lst} for log in logs]
            
        if not data_records:
            print(f"Fetching real Landsat 8 data for {area.name} from {start_year} to {current_year - 1}...")
            data_records = fetch_historical_thermal_data(area.lat, area.lon, start_year, current_year - 1)
            
            # Save fetched data to the database for future use
            if data_records:
                try:
                    TemperatureLog.query.filter_by(area_id=area.id).delete()
                    for rec in data_records:
                        log = TemperatureLog(area_id=area.id, year=rec['year'], ndvi=rec['ndvi'], ndbi=rec['ndbi'], lst=rec['lst'])
                        db.session.add(log)
                    db.session.commit()
                except Exception as e:
                    db.session.rollback()
                    print(f"Warning: Could not save cache to DB, possibly due to concurrent write: {e}")
        
        custom_model = None
        if data_records:
            print(f"Successfully fetched {len(data_records)} years of historical data for {area.name}.")
            df = pd.DataFrame(data_records)
            # Train model locally for this specific area
            custom_model = train_model(df)
            
            # Use the most recent year's data as the current baseline indices
            latest_record = df.iloc[-1]
            curr_ndbi = latest_record['ndbi']
            curr_ndvi = latest_record['ndvi']
        else:
            print(f"Failed to fetch historical data for {area.name}. Using defaults.")
            curr_ndbi = 0.25 if "City" not in area.name else 0.4 
            curr_ndvi = 0.35 if "City" not in area.name else 0.15
        
        # Forecasted LST exclusively via ML Model
        pred_lst, fut_ndbi, fut_ndvi = predict_future_temperature(
            target_year, current_ndbi=curr_ndbi, current_ndvi=curr_ndvi, model=custom_model
        )
    except Exception as e:
        import traceback
        with open('error_log.txt', 'a') as f:
            f.write(traceback.format_exc() + '\n')
        return jsonify({"error": str(e)}), 500

    curr_ndbi_frontend = (curr_ndbi + 1) / 2
    fut_ndbi_frontend = (fut_ndbi + 1) / 2
    
    curr_is_hot = not (curr_ndbi < 0.3 and curr_ndvi > 0.2) or (curr_ndbi_frontend > 0.25)
    pred_is_hot = not (fut_ndbi < 0.3 and fut_ndvi > 0.2) or (fut_ndbi_frontend > 0.25)

    actionable_zones, heatmap_points, ndvi_points, ndbi_points = generate_actionable_zones(area.lat, area.lon, curr_is_hot or pred_is_hot)

    response = {
        "area": area.name,
        "lat": area.lat,
        "lon": area.lon,
        "baseline_temp": 32.0,
        "current_metrics": {
            "year": current_year,
            "temperature": round(curr_lst, 1),
            "ndbi": round((curr_ndbi + 1) / 2, 3),
            "status": "red_hot" if curr_is_hot else "green_normal",
            "suggestions": get_suggestions(curr_is_hot)
        },
        "forecast_metrics": {
            "year": target_year,
            "temperature": round(pred_lst, 1),
            "ndbi": round((fut_ndbi + 1) / 2, 3),
            "status": "red_hot" if pred_is_hot else "green_normal",
            "suggestions": get_suggestions(pred_is_hot)
        },
        "actionable_zones": actionable_zones,
        "heatmap_points": heatmap_points,
        "ndvi_points": ndvi_points,
        "ndbi_points": ndbi_points,
        "history": data_records
    }
    
    return jsonify(response), 200

def initial_ml_training():
    """Initialize GEE on startup and train a base dummy model just in case."""
    from gis_pipeline import initialize_gee
    with app.app_context():
        try:
            initialize_gee()
        except Exception as e:
            print(f"GEE initialization failed: {e}")
            
        print("Initializing base dummy model for fallback.")
        # Generate dummy dataset to train RF model
        # 100 random samples
        np_data = {
            'ndvi': [random.uniform(0.05, 0.6) for _ in range(100)],
            'ndbi': [random.uniform(0.1, 0.7) for _ in range(100)],
        }
        # Y = f(X)
        np_data['lst'] = [28.0 + (b * 15.0) - (v * 10.0) + random.uniform(-1,1) 
                          for v, b in zip(np_data['ndvi'], np_data['ndbi'])]
        
        df = pd.DataFrame(np_data)
        train_model(df)


if __name__ == '__main__':
    # Force initial model training with mock data on boot
    initial_ml_training()
    app.run(host='0.0.0.0', port=5000, debug=True)
