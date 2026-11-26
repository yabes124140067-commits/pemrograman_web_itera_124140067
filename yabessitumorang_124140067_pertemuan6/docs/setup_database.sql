-- Setup database PostgreSQL untuk aplikasi Pyramid (Pertemuan 6)
-- Jalankan sebagai superuser, misalnya:
--   psql -U postgres -f docs/setup_database.sql
-- atau tempel isinya ke Query Tool pgAdmin / DBeaver.

CREATE DATABASE pyramid_mahasiswa;
CREATE USER pyramid_user WITH ENCRYPTED PASSWORD 'pyramid_pass';
GRANT ALL PRIVILEGES ON DATABASE pyramid_mahasiswa TO pyramid_user;

-- PostgreSQL 15 ke atas: izin membuat objek pada schema public
\connect pyramid_mahasiswa
GRANT ALL ON SCHEMA public TO pyramid_user;
