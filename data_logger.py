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
    
    # Deteksi interval dari argumen (Bawaan: 5 detik)
    INTERVAL_DETIK = 5

    try:
        while True:
            # Ambil semua data root
            root_ref = db.reference()
            all_data = root_ref.get()

            if all_data and isinstance(all_data, dict):
                for key, dev_data in all_data.items():
                    # Hanya proses node yang punya awalan sapi
                    if str(key).startswith('sapi') and isinstance(dev_data, dict):
                        is_recording = dev_data.get('is_recording', False)
                        
                        if is_recording:
                            # Mode Rekam ON!
                            suhu = float(dev_data.get('suhu', 0))
                            suhu_lingkungan = float(dev_data.get('suhu_lingkungan', 0))
                            lembap = float(dev_data.get('lembap', 0))
                            acc_x = float(dev_data.get('acc_x', 0))
                            acc_y = float(dev_data.get('acc_y', 0))
                            acc_z = float(dev_data.get('acc_z', 0))
                            gyro_x = float(dev_data.get('gyro_x', 0))
                            gyro_y = float(dev_data.get('gyro_y', 0))
                            gyro_z = float(dev_data.get('gyro_z', 0))

                            # Default label (harus dirubah/dinilai nanti setelah data kumpul)
                            status_kesehatan = None
                            status_aktivitas = None

                            conn = get_mysql_connection()
                            if conn:
                                try:
                                    cursor = conn.cursor()
                                    sql = """INSERT INTO sensor_data 
                                             (device, suhu, suhu_lingkungan, lembap, 
                                              acc_x, acc_y, acc_z, gyro_x, gyro_y, gyro_z, 
                                              status_kesehatan, status_aktivitas, created_at, updated_at) 
                                             VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())"""
                                    val = (key, suhu, suhu_lingkungan, lembap, 
                                           acc_x, acc_y, acc_z, gyro_x, gyro_y, gyro_z, 
                                           status_kesehatan, status_aktivitas)
                                    cursor.execute(sql, val)
                                    conn.commit()
                                    print(f"[REKAM] {key} tersimpan ke MySQL. Suhu: {suhu}C, Gyro X: {gyro_x}")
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
