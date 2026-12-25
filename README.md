# Gym API (FastAPI + PostgreSQL)

Implementasi REST API berdasarkan skema `debug_body_gym.sql`.

## Struktur Proyek
- `.env.example` — Template konfigurasi PostgreSQL localhost
- `db.py` — Koneksi PostgreSQL menggunakan `psycopg` + `python-dotenv`
- `schemas.py` — Validasi request/response Pydantic
- `main.py` — Endpoint CRUD & JOIN
- `postman_collection.json` — Koleksi pengujian Postman

## Menjalankan
1. Buat database PostgreSQL `gym_db` lalu jalankan `debug_body_gym.sql`.
2. Salin `.env.example` menjadi `.env` dan sesuaikan kredensial.
3. Install dependensi: `pip install -r requirements.txt`
4. Jalankan server: `uvicorn main:app --reload --host 0.0.0.0 --port 8000`
5. Buka `http://localhost:8000/docs` atau gunakan Postman.
