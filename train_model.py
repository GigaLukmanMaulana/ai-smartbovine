import mysql.connector
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
import pickle

print("Mengambil data dari MySQL...")

# Koneksi MySQL
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="smartbovine"
)

# Ambil data yang sudah ada label nya
df = pd.read_sql("""
    SELECT suhu, suhu_lingkungan, lembap,
           acc_x, acc_y, acc_z,
           gyro_x, gyro_y, gyro_z,
           status_kesehatan, status_aktivitas
    FROM sensor_data
    WHERE status_kesehatan IS NOT NULL
    AND status_aktivitas IS NOT NULL
""", conn)
conn.close()

print(f"Total data: {len(df)} baris")
print(df['status_kesehatan'].value_counts())
print(df['status_aktivitas'].value_counts())

# ========================
# FITUR (INPUT) AI
# ========================
features = ['suhu', 'suhu_lingkungan', 'lembap',
            'acc_x', 'acc_y', 'acc_z',
            'gyro_x', 'gyro_y', 'gyro_z']

X = df[features]

# ========================
# MODEL 1: Status Kesehatan
# ========================
print("\n--- Training Model Kesehatan ---")
y_kesehatan = df['status_kesehatan']

X_train, X_test, y_train, y_test = train_test_split(
    X, y_kesehatan, test_size=0.2, random_state=42
)

model_kesehatan = RandomForestClassifier(n_estimators=100, random_state=42)
model_kesehatan.fit(X_train, y_train)

y_pred = model_kesehatan.predict(X_test)
print(f"Akurasi Model Kesehatan: {accuracy_score(y_test, y_pred) * 100:.2f}%")
print(classification_report(y_test, y_pred))

# ========================
# MODEL 2: Status Aktivitas
# ========================
print("\n--- Training Model Aktivitas ---")
y_aktivitas = df['status_aktivitas']

X_train2, X_test2, y_train2, y_test2 = train_test_split(
    X, y_aktivitas, test_size=0.2, random_state=42
)

model_aktivitas = RandomForestClassifier(n_estimators=100, random_state=42)
model_aktivitas.fit(X_train2, y_train2)

y_pred2 = model_aktivitas.predict(X_test2)
print(f"Akurasi Model Aktivitas: {accuracy_score(y_test2, y_pred2) * 100:.2f}%")
print(classification_report(y_test2, y_pred2))

# ========================
# SIMPAN MODEL
# ========================
with open('model_kesehatan.pkl', 'wb') as f:
    pickle.dump(model_kesehatan, f)

with open('model_aktivitas.pkl', 'wb') as f:
    pickle.dump(model_aktivitas, f)

print("\nModel berhasil disimpan!")
print("- model_kesehatan.pkl")
print("- model_aktivitas.pkl")