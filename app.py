from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import os

app = Flask(__name__)
CORS(app)

# koneksi database
def connect_db():
    conn = sqlite3.connect('studio.db')
    conn.row_factory = sqlite3.Row
    return conn

# init database
conn = connect_db()
conn.execute("""
CREATE TABLE IF NOT EXISTS booking (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nama TEXT,
    tanggal TEXT,
    jam TEXT,
    studio TEXT,
    metode_bayar TEXT,
    status_bayar TEXT
)
""")
conn.commit()

@app.route('/')
def home():
    return "Backend Melodia Space Running 🚀"

# GET booking
@app.route('/api/booking', methods=['GET'])
def get_booking():
    conn = connect_db()
    data = conn.execute("SELECT * FROM booking ORDER BY id DESC").fetchall()

    hasil = []
    for x in data:
        hasil.append({
            "id": x["id"],
            "nama": x["nama"],
            "tanggal": x["tanggal"],
            "jam": x["jam"],
            "studio": x["studio"],
            "metode_bayar": x["metode_bayar"],
            "status_bayar": x["status_bayar"]
        })

    return jsonify(hasil)

# POST booking (FIX AMAN - TIDAK ERROR)
@app.route('/api/booking', methods=['POST'])
def add_booking():
    data = request.json

    conn = connect_db()

    nama = data.get("nama")
    tanggal = data.get("tanggal")
    jam = data.get("jam")
    studio = data.get("studio", "Studio 1")
    metode_bayar = data.get("metode_bayar", "Cash")

    cek = conn.execute(
        """
        SELECT * FROM booking
        WHERE tanggal=? AND jam=? AND studio=?
        """,
        (tanggal, jam, studio)
    ).fetchone()

    if cek:
        return jsonify({"message": "Jadwal sudah dibooking"}), 400

    status = "Belum Bayar"
    if metode_bayar != "Cash":
        status = "Lunas"

    conn.execute(
        """
        INSERT INTO booking
        (nama, tanggal, jam, studio, metode_bayar, status_bayar)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (nama, tanggal, jam, studio, metode_bayar, status)
    )

    conn.commit()

    return jsonify({"message": "Booking berhasil"})

# DELETE booking
@app.route('/api/booking/<int:id>', methods=['DELETE'])
def hapus_booking(id):
    conn = connect_db()
    conn.execute("DELETE FROM booking WHERE id=?", (id,))
    conn.commit()

    return jsonify({"message": "Booking dibatalkan"})

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)