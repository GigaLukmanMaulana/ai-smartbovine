from flask import Flask, request, jsonify
import pickle
import numpy as np
import pandas as pd

app = Flask(__name__)

with open('model_kesehatan.pkl', 'rb') as f:
    model_kesehatan = pickle.load(f)


@app.route('/')
def index():
    return jsonify({'status': 'AI Sapi API berjalan!'})

@app.route('/predict', methods=['POST', 'GET'])
def predict():
    try:
        # Ambil data: dukung json, form-data, atau query params
        data = request.get_json(silent=True) or request.form or request.args or {}
    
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

        # Prediksi Kesehatan (AI) - Pakai DataFrame untuk menghilangkan UserWarning
        kolom_fitur = ['suhu', 'suhu_lingkungan', 'lembap', 'acc_x', 'acc_y', 'acc_z', 'gyro_x', 'gyro_y', 'gyro_z']
        df_features = pd.DataFrame(features, columns=kolom_fitur)
        status_kesehatan = model_kesehatan.predict(df_features)[0]

        # Prediksi Aktivitas (Algoritma Heuristik Lanjutan untuk Sensor di Leher)
        # 1. Baca data accelerometer (untuk mendeteksi postur leher/kemiringan)
        acc_x = float(data.get('acc_x', 0))
        acc_y = float(data.get('acc_y', 0))
        acc_z = float(data.get('acc_z', 0))
        
        # 2. Baca data gyroscope (untuk mendeteksi pergerakan/geleng kepala)
        gyro_x = float(data.get('gyro_x', 0))
        gyro_y = float(data.get('gyro_y', 0))
        gyro_z = float(data.get('gyro_z', 0))
        
        # Hitung intensitas pergerakan (seberapa cepat kepala bergerak)
        gyro_magnitude = abs(gyro_x) + abs(gyro_y) + abs(gyro_z)
        acc_magnitude = abs(acc_x) + abs(acc_y) + abs(acc_z)
        
        # Logika Pengambilan Keputusan 
        # Jika perangkat didiamkan di meja, gravitasi bumi akan membuat acc_z beranjak ke ~1.0 (atau -1.0). 
        # Oleh karena itu, kita tidak dapat menjadikan acc_z absolut sebagai patokan aktivitas.
        # Kita melihat apakah ada 'ledakan' nilai di Gyroscope (pergerakan rotasi nyata)
        
        if gyro_magnitude > 8.0:
            # Gyro bergerak signifikan (sapi berjalan, merumput aktif, atau geleng-geleng)
            status_aktivitas = "Aktif"
        elif abs(acc_x) > 0.6 or abs(acc_y) > 0.6:
            # Sumbu X atau Y miring tajam (secara normal, sapi istirahat/postur diam nilai X dan Y mendekati 0)
            status_aktivitas = "Aktif"
        else:
            # Gyroscope rendah (tidak ada putaran), X & Y stabil (sensor cenderung datar/diam)
            status_aktivitas = "Diam"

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