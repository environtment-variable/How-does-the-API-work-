import sqlite3
import uuid

DB_FILE = "game.db"

def buat_kunci_pelanggan(nama_pembeli):
    # Membuat string acak unik standar global (UUID)
    kunci_acak = str(uuid.uuid4())
    
    # Daftarkan langsung ke database SQLite game.db Anda
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO api_keys (key_value, owner_name) VALUES (?, ?)", (kunci_acak, nama_pembeli))
    conn.commit()
    conn.close()
    
    print(f"--- LISENSI BARU BERHASIL DICATAT ---")
    print(f"Nama Pembeli : {nama_pembeli}")
    print(f"API Key Sewa : {kunci_acak}")
    print(f"--------------------------------------")
    print("Kirimkan kode API Key di atas ke pembeli agar mereka bisa mengakses API Anda.")

# Simulasi ada pembeli baru bernama Michael dari Inggris
nama = input("Masukkan nama pembeli baru (misal: Michael - UK): ")
buat_kunci_pelanggan(nama)
