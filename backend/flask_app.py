"""
Flask Backend API for Crop Yield Prediction (SVM)
Run: python app.py
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import json
import numpy as np
import pandas as pd
import os

app = Flask(__name__)
CORS(app)

# Load model and metadata
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
model = joblib.load(os.path.join(BASE_DIR, 'svm_model.pkl'))
with open(os.path.join(BASE_DIR, 'model_metadata.json')) as f:
    metadata = json.load(f)

@app.route('/api/metadata', methods=['GET'])
def get_metadata():
    return jsonify(metadata)

@app.route('/api/predict', methods=['POST'])
def predict():
    try:
        data = request.json

        area = data['area']
        item = data['item']
        year = float(data['year'])
        rainfall = float(data['rainfall'])
        pesticides = float(data['pesticides'])
        avg_temp = float(data['avg_temp'])

        # Feature engineering
        log_pesticides = np.log1p(pesticides)
        rainfall_per_temp = rainfall / (avg_temp + 1)
        pesticide_per_temp = pesticides / (avg_temp + 1)
        years_since_1990 = year - 1990

        rainfall_normalized = rainfall / 1000
        rainfall_squared = rainfall ** 2
        temp_squared = avg_temp ** 2
        rainfall_temp_interaction = rainfall * avg_temp

        input_df = pd.DataFrame([{
            'Area': area,
            'Item': item,
            'Year': year,
            'average_rain_fall_mm_per_year': rainfall,
            'pesticides_tonnes': pesticides,
            'log_pesticides': log_pesticides,
            'avg_temp': avg_temp,
            'rainfall_per_temp': rainfall_per_temp,
            'pesticide_per_temp': pesticide_per_temp,
            'years_since_1990': years_since_1990,
            'rainfall_normalized': rainfall_normalized,
            'rainfall_squared': rainfall_squared,
            'temp_squared': temp_squared,
            'rainfall_temp_interaction': rainfall_temp_interaction
        }])

        log_pred = model.predict(input_df)[0]
        prediction = float(np.expm1(log_pred))

        return jsonify({
            'prediction': round(prediction, 2),
            'prediction_kg_per_ha': round(prediction / 10, 2),
            'status': 'success'
        })

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 400

if __name__ == '__main__':
    print("🌾 Crop Yield SVM API running on http://localhost:5000")
    app.run(debug=True, port=5000)
