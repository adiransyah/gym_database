# Gym API (FastAPI + PostgreSQL)

Penulis: Muhammad Cahaya Adiransyah Tasman - 10124801  
Repository: https://github.com/adiransyah

## Menjalankan
1. Salin `.env.example` menjadi `.env` dan isi `DB_PASSWORD`.
2. Pastikan skema `debug_body_gym.sql` sudah di-import ke database PostgreSQL di `localhost:5432` (`DB_NAME=postgres`, atau ubah sesuai database Anda).
3. `pip install -r requirements.txt`
4. `uvicorn main:app --reload --host 0.0.0.0 --port 8000`
5. Import `postman_collection.json` ke Postman untuk pengujian.
