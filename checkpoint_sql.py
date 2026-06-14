from flask import Flask, jsonify, request
import sqlite3

app = Flask(__name__)
DB_FILE = "game.db"

# 🏗️ Fungsi untuk inisialisasi Database SQLite
def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    # Tabel pengguna game
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id TEXT PRIMARY KEY,
            pos TEXT NOT NULL
        )
    ''')
    # Tabel Baru: Menyimpan API Key Pelanggan yang Aktif
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS api_keys (
            key_value TEXT PRIMARY KEY,
            owner_name TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def cek_keamanan():
    # Membaca kunci yang dikirim pelanggan lewat Header permintaan
    user_key = request.headers.get('X-API-KEY')

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT owner_name FROM api_keys WHERE key_value = ?", (user_key,))
    pembeli = cursor.fetchone()
    conn.close()

    return pembeli # Mengembalikan nama pembeli jika kunci sah, atau None jika palsu

GRAPH = {
    "1": ["2", "3", "4", "5", "6"],
    "2": ["3", "4", "5", "6"],
    "3": ["4", "5", "6"],
    "4": ["5", "6", "1"],
    "5": ["6"],
    "6": []
}

@app.route('/start/<user_id>')
def start(user_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    # INSERT atau REPLACE jika user sudah ada (Reset ke Pos 1)
    cursor.execute("INSERT OR REPLACE INTO users (user_id, pos) VALUES (?, '1')", (user_id,))
    conn.commit()
    conn.close()
    
    return jsonify({
        "user": user_id, "pos": "1", "bisa_ke": GRAPH["1"],
        "note": "Dari 1 bisa kemana aja. 4 adalah checkpoint balik ke 1. Tersimpan di SQLite!"
    })

@app.route('/pindah', methods=['POST'])
def pindah():
    data = request.json
    user_id, tujuan = data['user'], data['tujuan']

    # Ambil posisi sekarang dari database
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT pos FROM users WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    
    pos_sekarang = row[0] if row else "1"
    pilihan = GRAPH.get(pos_sekarang, [])

    if tujuan in pilihan:
        # Update posisi baru ke SQLite
        cursor.execute("UPDATE users SET pos = ? WHERE user_id = ?", (tujuan, user_id))
        conn.commit()
        conn.close()

        pesan = f"Pindah {pos_sekarang} -> {tujuan}"
        if tujuan == "1" and pos_sekarang == "4":
            pesan = "Reset! Balik dari 4 ke Start 1"

        return jsonify({"user": user_id, "pos": tujuan, "bisa_ke": GRAPH.get(tujuan, []), "pesan": pesan})
    else:
        conn.close()
        return jsonify({"error": f"Dari {pos_sekarang} gak bisa ke {tujuan}", "bisa_ke": pilihan}), 400

@app.route('/cek/<user_id>')
def cek(user_id):
    pembeli = cek_keamanan()
    if not pembeli:
        return jsonify({"error": "Akses Ditolak! API Key Anda salah atau belum membayar sewa."}), 401

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT pos FROM users WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()

    pos = row[0] if row else "belum start"
    return jsonify({"user": user_id, "pos": pos, "diakses_oleh_klien": pembeli[0]})

if __name__ == '__main__':
    init_db() # Jalankan pembuatan database saat startup
    app.run(host='0.0.0.0', port=5000)
