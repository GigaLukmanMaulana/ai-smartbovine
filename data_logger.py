import firebase_admin
from firebase_admin import credentials, db
import mysql.connector
import time
import os
import sys

# Konfigurasi Path
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SERVICE_ACCOUNT_PATH = os.path.join(SCRIPT_DIR, '..', 'frontsapi', 'ai_monitor', 'serviceAccountKey.json')
DATABASE_URL = 'https://smartsapi-default-rtdb.asia-southeast1.firebasedatabase.app/'

# Inisialisasi Firebase
if not firebase_admin._apps:
    try:
        cred = credentials.Certificate(SERVICE_ACCOUNT_PATH)
        firebase_admin.initialize_app(cred, {'databaseURL': DATABASE_URL})
        print("[OK] Firebase Admin SDK Terhubung")
    except Exception as e:
        print(f"[X] Gagal menghubungkan Firebase: {e}")
        sys.exit(1)

def get_mysql_connection():
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="smartbovine"
        )
    except Exception as e:
        print(f"[X] Gagal menghubungkan MySQL (Cek apakah XAMPP/Laragon menyala): {e}")
        return None

def main():
    print("="*50)
    print("   SmartBovine FIELD DATA LOGGER (Mode Latih)")
    print("="*50)
    print("Memantau sensor sapi dari Firebase...")
    print("Tekan Ctrl + C untuk berhenti.\n")

    INTERVAL_DETIK = 5

    try:
        while True:
            root_ref = db.reference()
            all_data = root_ref.get()

            if all_data and isinstance(all_data, dict):
                for key, dev_data in all_data.items():
                    if str(key).startswith('sapi') and isinstance(dev_data, dict):
                        is_recording = dev_data.get('is_recording', False)

                        # Sensor wajib (ON 24 jam)
                        suhu             = float(dev_data.get('suhu', 0))
                        suhu_lingkungan  = float(dev_data.get('suhu_lingkungan', 0))
                        lembap           = float(dev_data.get('lembap', 0))
                        acc_x            = float(dev_data.get('acc_x', 0))
                        acc_y            = float(dev_data.get('acc_y', 0))
                        acc_z            = float(dev_data.get('acc_z', 0))
                        gyro_x           = float(dev_data.get('gyro_x', 0))
                        gyro_y           = float(dev_data.get('gyro_y', 0))
                        gyro_z           = float(dev_data.get('gyro_z', 0))

                        # Data GPS (opsional, bisa None jika belum ada di Firebase)
                        latitude  = dev_data.get('latitude', None)
                        longitude = dev_data.get('longitude', None)
                        kmph      = dev_data.get('kmph', None)
                        if latitude  is not None: latitude  = float(latitude)
                        if longitude is not None: longitude = float(longitude)
                        if kmph      is not None: kmph      = float(kmph)

                        # Default label AI
                        status_kesehatan = None
                        status_aktivitas = None

                        conn = get_mysql_connection()
                        if conn:
                            try:
                                cursor = conn.cursor()

                                # Otomatis hapus data lebih lama dari 7 hari (dieksekusi sekali setiap loop)
                                cursor.execute("DELETE FROM data1 WHERE created_at < NOW() - INTERVAL 7 DAY")

                                if is_recording:
                                    # =======================================================
                                    # FUNGSI 1: TABEL DATA1 (GRAFIK RIWAYAT HP)
                                    # =======================================================
                                    sql_data1 = """INSERT INTO data1
                                                   (id_perangkat, suhu, suhu_lingkungan, acc_x, acc_y, acc_z, created_at, updated_at)
                                                   VALUES (%s, %s, %s, %s, %s, %s, NOW(), NOW())"""
                                    val_data1 = (key, suhu, suhu_lingkungan, acc_x, acc_y, acc_z)
                                    cursor.execute(sql_data1, val_data1)

                                    # =======================================================
                                    # FUNGSI 2: TABEL SENSOR_DATA (DATASET LENGKAP)
                                    # =======================================================
                                    sql = """INSERT INTO sensor_data
                                             (device, suhu, suhu_lingkungan, lembap,
                                              acc_x, acc_y, acc_z, gyro_x, gyro_y, gyro_z,
                                              status_kesehatan, status_aktivitas, created_at, updated_at)
                                             VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())"""
                                    val = (key, suhu, suhu_lingkungan, lembap,
                                           acc_x, acc_y, acc_z, gyro_x, gyro_y, gyro_z,
                                           status_kesehatan, status_aktivitas)
                                    cursor.execute(sql, val)
                                    print(f"[REKAM DATA ON] {key}: Tersimpan ke tabel data1 dan sensor_data.")
                                else:
                                    print(f"[REKAM DATA MATI] {key}: Tidak disimpan ke database lokal.")

                                # =======================================================
                                # FUNGSI 3: TABEL LOKASI_SAPI_1 (ON 24 JAM, dari Firebase)
                                # =======================================================
                                if latitude is not None and longitude is not None:
                                    sql_lokasi = """INSERT INTO lokasi_sapi_1
                                                    (device, latitude, longitude, kmph, created_at, updated_at)
                                                    VALUES (%s, %s, %s, %s, NOW(), NOW())"""
                                    val_lokasi = (key, latitude, longitude, kmph)
                                    cursor.execute(sql_lokasi, val_lokasi)
                                    print(f"[LOKASI OK] {key}: lat={latitude}, lon={longitude}, kmph={kmph}")
                                else:
                                    print(f"[LOKASI SKIP] {key}: Data GPS tidak ada di Firebase node '{key}'.")

                                conn.commit()

                            except Exception as e:
                                print(f"[X] Gagal insert MySQL: {e}")
                            finally:
                                cursor.close()
                                conn.close()

            time.sleep(INTERVAL_DETIK)

    except KeyboardInterrupt:
        print("\n\n[INFO] Data Logger dimatikan.")
        sys.exit(0)

if __name__ == "__main__":
    main()