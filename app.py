from flask import Flask, request, jsonify
import pickle
import numpy as np

app = Flask(__name__)

# Load model
with open('model_kesehatan.pkl', 'rb') as f:
    model_kesehatan = pickle.load(f)

with open('model_aktivitas.pkl', 'rb') as f:
    model_aktivitas = pickle.load(f)

@app.route('/')
def index():
    return jsonify({'status': 'AI Sapi API berjalan!'})

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
    
        # Ambil fitur dari request dan pastikan tipenya float
        features = [[
            float(data.get('suhu', 0)),
            float(data.get('suhu_lingkungan', 0)),
            float(data.get('lembap', 0)),
            float(data.get('acc_x', 0)),
            float(data.get('acc_y', 0)),
            float(data.get('acc_z', 0)),
            float(data.get('gyro_x', 0)),
            float(data.get('gyro_y', 0)),
            float(data.get('gyro_z', 0))
        ]]

        # Prediksi
        status_kesehatan = model_kesehatan.predict(features)[0]
        status_aktivitas = model_aktivitas.predict(features)[0]

        return jsonify({
            'status': 'success',
            'status_kesehatan': status_kesehatan,
            'status_aktivitas': status_aktivitas
        })

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 400

if __name__ == '__main__':
    app.run(debug=True, port=5000)