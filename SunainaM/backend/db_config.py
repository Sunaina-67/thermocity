"""
Database Configuration using SQLAlchemy.
By default using SQLite for portability, ease of setup, and local development.
Change SQLALCHEMY_DATABASE_URI to MySQL if/when needed:
'mysql+pymysql://user:password@localhost/thermocity'
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class AreaData(db.Model):
    __tablename__ = 'area_data'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    lat = db.Column(db.Float, nullable=False)
    lon = db.Column(db.Float, nullable=False)

class TemperatureLog(db.Model):
    __tablename__ = 'temperature_logs'
    id = db.Column(db.Integer, primary_key=True)
    area_id = db.Column(db.Integer, db.ForeignKey('area_data.id'), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    ndvi = db.Column(db.Float, nullable=False) # Vegetation index
    ndbi = db.Column(db.Float, nullable=False) # Built-up index
    lst = db.Column(db.Float, nullable=False)  # Land Surface Temperature
    
    area = db.relationship('AreaData', backref=db.backref('logs', lazy=True))

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    phone = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

def init_db(app):
    # Using local portable database for automated setup. 
    # To use MySQL natively later, switch out SQLite for: 'mysql+pymysql://username:password@localhost/thermocity'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///thermocity_auth.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)
    
    with app.app_context():
        db.create_all()
        _seed_mock_data()

def _seed_mock_data():
    """Seeds initial mock data if the database is empty."""
    if AreaData.query.first() is None:
        mock_areas = [
            # Bangalore Areas
            {"name": "Indiranagar, Bangalore", "lat": 12.9784, "lon": 77.6408},
            {"name": "Koramangala, Bangalore", "lat": 12.9352, "lon": 77.6245},
            {"name": "Whitefield, Bangalore", "lat": 12.9698, "lon": 77.7499},
            {"name": "Jayanagar, Bangalore", "lat": 12.9299, "lon": 77.5826},
            {"name": "Malleswaram, Bangalore", "lat": 13.0031, "lon": 77.5643},
            {"name": "Electronic City, Bangalore", "lat": 12.8452, "lon": 77.6602},
            {"name": "HSR Layout, Bangalore", "lat": 12.9121, "lon": 77.6446},
            {"name": "BTM Layout, Bangalore", "lat": 12.9166, "lon": 77.6101},
            {"name": "Yelahanka, Bangalore", "lat": 13.1007, "lon": 77.5963},
            {"name": "Basavanagudi, Bangalore", "lat": 12.9406, "lon": 77.5738},
        ]
        for a in mock_areas:
            area = AreaData(name=a['name'], lat=a['lat'], lon=a['lon'])
            db.session.add(area)
        db.session.commit()
