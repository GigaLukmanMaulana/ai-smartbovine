import mysql.connector
import random
import numpy as np

# Koneksi ke MySQL
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="smartbovine"
)
cursor = conn.cursor()

print("Generating data simulasi sapi...")

def generate_sehat():
    return {
        'device': 'sapi_1',
        'suhu': round(random.uniform(38.0, 39.5), 2),        # suhu normal sapi
        'suhu_lingkungan': round(random.uniform(24.0, 30.0), 2),
        'lembap': round(random.uniform(60.0, 80.0), 2),
        'acc_x': round(random.uniform(-0.3, 0.3), 3),
        'acc_y': round(random.uniform(-0.3, 0.3), 3),
        'acc_z': round(random.uniform(0.8, 1.2), 3),
        'gyro_x': round(random.uniform(-10, 10), 3),
        'gyro_y': round(random.uniform(-10, 10), 3),
        'gyro_z': round(random.uniform(-5, 5), 3),
        'status_kesehatan': 'Sehat',
        'status_aktivitas': random.choice(['Aktif', 'Diam'])
    }

def generate_sakit():
    return {
        'device': 'sapi_1',
        'suhu': round(random.uniform(40.0, 42.0), 2),        # suhu tinggi = sakit
        'suhu_lingkungan': round(random.uniform(24.0, 30.0), 2),
        'lembap': round(random.uniform(60.0, 80.0), 2),
        'acc_x': round(random.uniform(-0.1, 0.1), 3),        # gerakan minim
        'acc_y': round(random.uniform(-0.1, 0.1), 3),
        'acc_z': round(random.uniform(0.9, 1.1), 3),
        'gyro_x': round(random.uniform(-3, 3), 3),
        'gyro_y': round(random.uniform(-3, 3), 3),
        'gyro_z': round(random.uniform(-2, 2), 3),
        'status_kesehatan': 'Sakit',
        'status_aktivitas': 'Diam'                            # sapi sakit cenderung diam
    }

def generate_heat_stress():
    return {
        'device': 'sapi_1',
        'suhu': round(random.uniform(39.5, 40.5), 2),        # suhu tinggi
        'suhu_lingkungan': round(random.uniform(32.0, 40.0), 2), # lingkungan panas
        'lembap': round(random.uniform(80.0, 95.0), 2),      # lembap tinggi
        'acc_x': round(random.uniform(-0.5, 0.5), 3),        # gelisah
        'acc_y': round(random.uniform(-0.5, 0.5), 3),
        'acc_z': round(random.uniform(0.7, 1.3), 3),
        'gyro_x': round(random.uniform(-20, 20), 3),         # banyak gerak gelisah
        'gyro_y': round(random.uniform(-20, 20), 3),
        'gyro_z': round(random.uniform(-10, 10), 3),
        'status_kesehatan': 'Heat Stress',
        'status_aktivitas': 'Aktif'                          # gelisah = aktif
    }

# Generate 300 data per kategori = 900 total
categories = [
    (generate_sehat, 300),
    (generate_sakit, 300),
    (generate_heat_stress, 300)
]

total = 0
for generator, count in categories:
    for _ in range(count):
        data = generator()
        cursor.execute("""
            INSERT INTO sensor_data 
            (device, suhu, suhu_lingkungan, lembap, acc_x, acc_y, acc_z, 
             gyro_x, gyro_y, gyro_z, status_kesehatan, status_aktivitas, 
             created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
        """, (
            data['device'], data['suhu'], data['suhu_lingkungan'],
            data['lembap'], data['acc_x'], data['acc_y'], data['acc_z'],
            data['gyro_x'], data['gyro_y'], data['gyro_z'],
            data['status_kesehatan'], data['status_aktivitas']
        ))
        total += 1

conn.commit()
cursor.close()
conn.close()

print(f"Berhasil generate {total} data simulasi!")
print("- Sehat      : 300 data")
print("- Sakit      : 300 data")
print("- Heat Stress: 300 data")