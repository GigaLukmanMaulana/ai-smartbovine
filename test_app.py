import pytest
from app import app
import json

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

# Whitebox Testing: Path index route
def test_index(client):
    response = client.get('/')
    assert response.status_code == 200
    assert response.get_json()['status'] == 'AI Sapi API berjalan!'

# Whitebox Testing: Path predict dengan gyro tinggi -> "Aktif"
def test_predict_aktivitas_aktif_gyro(client):
    data = {
        'suhu': 38.5,
        'suhu_lingkungan': 30.0,
        'lembap': 60,
        'acc_x': 0.1,
        'acc_y': 0.1,
        'acc_z': 9.8,
        'gyro_x': 5.0,
        'gyro_y': 4.0, # gyro_magnitude = 9.0 (> 8.0)
        'gyro_z': 0.0
    }
    response = client.post('/predict', data=json.dumps(data), content_type='application/json')
    assert response.status_code == 200
    result = response.get_json()
    assert result['status'] == 'success'
    assert result['status_aktivitas'] == 'Aktif'
    assert 'status_kesehatan' in result

# Whitebox Testing: Path predict dengan acc tinggi -> "Aktif"
def test_predict_aktivitas_aktif_acc(client):
    data = {
        'suhu': 38.5,
        'suhu_lingkungan': 30.0,
        'lembap': 60,
        'acc_x': 0.7, # abs(acc_x) > 0.6
        'acc_y': 0.1,
        'acc_z': 9.8,
        'gyro_x': 1.0,
        'gyro_y': 1.0, # gyro_magnitude = 2.0 (< 8.0)
        'gyro_z': 0.0
    }
    response = client.post('/predict', data=json.dumps(data), content_type='application/json')
    assert response.status_code == 200
    result = response.get_json()
    assert result['status_aktivitas'] == 'Aktif'

# Whitebox Testing: Path predict stabil -> "Diam"
def test_predict_aktivitas_diam(client):
    data = {
        'suhu': 38.5,
        'suhu_lingkungan': 30.0,
        'lembap': 60,
        'acc_x': 0.1,
        'acc_y': 0.1,
        'acc_z': 9.8,
        'gyro_x': 0.1,
        'gyro_y': 0.1,
        'gyro_z': 0.1
    }
    response = client.post('/predict', data=json.dumps(data), content_type='application/json')
    assert response.status_code == 200
    result = response.get_json()
    assert result['status_aktivitas'] == 'Diam'

# Whitebox Testing: Path Exception Catch Error 400
def test_predict_error_invalid_data(client):
    data = {
        'suhu': 'huruf', # Ini akan menyebabkan float('huruf') gagal (ValueError)
        'suhu_lingkungan': 30.0,
    }
    response = client.post('/predict', data=json.dumps(data), content_type='application/json')
    assert response.status_code == 400
    result = response.get_json()
    assert result['status'] == 'error'
    assert 'could not convert string to float' in result['message']
