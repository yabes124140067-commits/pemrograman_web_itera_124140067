# Laporan Praktikum Pertemuan 6 — Pyramid Framework

## Identitas Mahasiswa

- **Nama:** Yabes Situmorang
- **NIM:** 124140067
- **Kelas:** RB
- **Mata Kuliah:** Praktikum Pengembangan Aplikasi Web (Teknik Informatika, ITERA)

## Deskripsi Aplikasi

Aplikasi **RESTful API Manajemen Data Mahasiswa dan Matakuliah** dibangun
dengan **Pyramid**, **SQLAlchemy ORM**, dan **PostgreSQL**. Proyek ini
merupakan pengembangan dari aplikasi CRUD mahasiswa pada modul praktikum,
dengan tambahan modul **Matakuliah** lengkap dengan model, migrasi Alembic,
seeding, view, dan route sendiri.

Fitur utama:

- CRUD penuh (Create, Read, Update, Delete) untuk dua resource:
  `mahasiswa` dan `matakuliah`.
- Respons JSON dengan status code yang tepat: `200`, `400`, dan `404`.
- Validasi field wajib, validasi format tanggal (`YYYY-MM-DD`), validasi
  nilai `sks`/`semester` (integer lebih dari 0), serta pencegahan duplikasi
  `nim` dan `kode_mk`.
- Migrasi skema database dengan **Alembic** dan data awal (_seeding_).
- Transaksi otomatis per request melalui `pyramid_tm` + `zope.sqlalchemy`.
- Halaman penguji API sederhana di `/static/api-console.html`.
- Unit test dengan `pytest` (18 tes, seluruhnya lulus).

## Struktur Direktori

```text
yabessitumorang_124140067_pertemuan6/
├── development.ini
├── production.ini
├── setup.py
├── pytest.ini
├── README.md
├── .gitignore
├── docs/
│   ├── pengujian_api.md
│   ├── setup_database.sql
│   ├── screenshot_mahasiswa.png
│   ├── screenshot_matakuliah.png
│   ├── screenshot_update.png
│   ├── screenshot_delete.png
│   ├── screenshot_validasi.png
│   └── screenshot_notfound.png
└── pyramid_mahasiswa/
    ├── __init__.py
    ├── routes.py
    ├── pshell.py
    ├── tests.py
    ├── alembic/
    │   ├── env.py
    │   ├── script.py.mako
    │   └── versions/
    │       ├── 20261124_create_mahasiswa_table.py
    │       └── 20261124_create_matakuliah_table.py
    ├── models/
    │   ├── __init__.py
    │   ├── meta.py
    │   ├── mahasiswa.py
    │   └── matakuliah.py
    ├── scripts/
    │   ├── __init__.py
    │   └── initialize_db.py
    ├── static/
    │   └── api-console.html
    ├── templates/
    │   ├── 404.jinja2
    │   └── layout.jinja2
    └── views/
        ├── __init__.py
        ├── default.py
        ├── mahasiswa.py
        ├── matakuliah.py
        └── notfound.py
```

## Prasyarat

- Python 3.10+ (proyek ini diuji pada Python 3.14)
- PostgreSQL 14+ (diuji pada PostgreSQL 18)
- Terminal PowerShell / Bash

## 1. Instalasi

```bash
cd yabessitumorang_124140067_pertemuan6

# Windows (PowerShell)
python -m venv venv
venv\Scripts\Activate.ps1

# macOS / Linux
# python3 -m venv venv && source venv/bin/activate

pip install --upgrade pip setuptools
pip install -e ".[testing]"
```

## 2. Menyiapkan Database PostgreSQL

Jalankan sebagai superuser PostgreSQL (lewat `psql`, pgAdmin Query Tool,
atau DBeaver):

```sql
CREATE DATABASE pyramid_mahasiswa;
CREATE USER pyramid_user WITH ENCRYPTED PASSWORD 'pyramid_pass';
GRANT ALL PRIVILEGES ON DATABASE pyramid_mahasiswa TO pyramid_user;

-- PostgreSQL 15 ke atas: berikan akses schema public
\c pyramid_mahasiswa
GRANT ALL ON SCHEMA public TO pyramid_user;
```

Perintah yang sama juga tersedia di `docs/setup_database.sql`.

Connection string ada di `development.ini` dan `production.ini`:

```ini
sqlalchemy.url = postgresql://pyramid_user:pyramid_pass@localhost:5432/pyramid_mahasiswa
```

> Catatan: `setup.py` memasang `psycopg2-binary` **dan** `psycopg[binary]`.
> SQLAlchemy 2.1 memakai `psycopg` sebagai driver bawaan untuk URL
> `postgresql://`, sedangkan SQLAlchemy 2.0 memakai `psycopg2`, sehingga
> keduanya aman.

## 3. Migrasi Database & Seeding

```bash
# Membuat tabel mahasiswa dan matakuliah
alembic -c development.ini upgrade head

# Mengisi data awal (2 mahasiswa + 3 mata kuliah)
python -m pyramid_mahasiswa.scripts.initialize_db development.ini
```

Perintah migrasi di atas menjalankan dua revisi:

| Revisi | Isi |
|---|---|
| `20261124_create_mahasiswa_table.py` | Tabel `mahasiswa` |
| `20261124_create_matakuliah_table.py` | Tabel `matakuliah` |

Verifikasi data langsung di PostgreSQL:

```bash
psql -h localhost -U pyramid_user -d pyramid_mahasiswa \
  -c "SELECT id, nim, nama, jurusan FROM mahasiswa;"
psql -h localhost -U pyramid_user -d pyramid_mahasiswa \
  -c "SELECT id, kode_mk, nama_mk, sks, semester FROM matakuliah;"
```

## 4. Menjalankan Server

```bash
pserve development.ini --reload
```

Server berjalan di `http://localhost:6543`. Halaman `/` menampilkan
ringkasan endpoint, dan `/static/api-console.html` menyediakan penguji API
berbasis browser (GET/POST/PUT/DELETE) yang dipakai untuk tangkapan layar
di laporan ini.

## 5. Endpoint REST API

### Mahasiswa

| Method | Endpoint | Fungsi | Status sukses |
|---|---|---|---|
| GET | `/api/mahasiswa` | Daftar seluruh mahasiswa | 200 |
| GET | `/api/mahasiswa/{id}` | Detail satu mahasiswa | 200 |
| POST | `/api/mahasiswa` | Tambah mahasiswa | 200 |
| PUT | `/api/mahasiswa/{id}` | Ubah data mahasiswa | 200 |
| DELETE | `/api/mahasiswa/{id}` | Hapus mahasiswa | 200 |

### Matakuliah

| Method | Endpoint | Fungsi | Status sukses |
|---|---|---|---|
| GET | `/api/matakuliah` | Daftar seluruh mata kuliah | 200 |
| GET | `/api/matakuliah/{id}` | Detail satu mata kuliah | 200 |
| POST | `/api/matakuliah` | Tambah mata kuliah | 200 |
| PUT | `/api/matakuliah/{id}` | Ubah data mata kuliah | 200 |
| DELETE | `/api/matakuliah/{id}` | Hapus mata kuliah | 200 |

Field wajib `matakuliah`: `kode_mk`, `nama_mk`, `sks`, `semester`.
Nilai `sks` dan `semester` harus bilangan bulat lebih dari 0.

## 6. Pengujian

### Unit test

```bash
pytest
```

Hasil: **18 passed** (pengujian view CRUD mahasiswa dan matakuliah,
termasuk kasus `400` dan `404`, memakai database SQLite in-memory agar
tidak bergantung pada server PostgreSQL saat pengujian).

### Pengujian manual dengan cURL

```bash
# READ ALL
curl -X GET http://localhost:6543/api/mahasiswa
curl -X GET http://localhost:6543/api/matakuliah

# CREATE
curl -X POST http://localhost:6543/api/matakuliah \
  -H "Content-Type: application/json" \
  -d '{"kode_mk":"IF4050","nama_mk":"Kecerdasan Buatan","sks":3,"semester":7}'

# UPDATE
curl -X PUT http://localhost:6543/api/matakuliah/1 \
  -H "Content-Type: application/json" \
  -d '{"nama_mk":"Pemrograman Web Lanjut","sks":4}'

# DELETE
curl -X DELETE http://localhost:6543/api/matakuliah/4
```

Transkrip lengkap seluruh request beserta status HTTP dan body respons
(asli dari eksekusi) ada di [`docs/pengujian_api.md`](docs/pengujian_api.md).

## 7. Tangkapan Layar Pengujian

Seluruh tangkapan layar diambil dari halaman penguji
`/static/api-console.html` yang mengirim request HTTP nyata ke server
Pyramid dan menampilkan status serta body respons.

### a. GET `/api/mahasiswa` — 200 OK

![Pengujian GET daftar mahasiswa](docs/screenshot_mahasiswa.png)

### b. POST `/api/matakuliah` — 200 OK

![Pengujian POST mata kuliah](docs/screenshot_matakuliah.png)

### c. PUT `/api/mahasiswa/1` — 200 OK

![Pengujian PUT mahasiswa](docs/screenshot_update.png)

### d. DELETE `/api/matakuliah/3` — 200 OK

![Pengujian DELETE mata kuliah](docs/screenshot_delete.png)

### e. POST `/api/mahasiswa` tanpa `nim` — 400 Bad Request

![Pengujian validasi 400](docs/screenshot_validasi.png)

### f. GET `/api/mahasiswa/9999` — 404 Not Found

![Pengujian 404](docs/screenshot_notfound.png)

## 8. Catatan Implementasi

- `routes.py` mendaftarkan lima route per resource dengan predikat
  `request_method`, sehingga `GET` dan `POST` pada path `/api/mahasiswa`
  (atau `/api/matakuliah`) tidak saling tertukar.
- `request.dbsession` disuntikkan oleh `pyramid_tm`; commit otomatis
  terjadi saat respons sukses dan rollback saat terjadi error.
- Pengecekan duplikasi `nim`/`kode_mk` dilakukan sebelum `INSERT` agar
  request tidak meninggalkan session dalam keadaan gagal transaksi.
- `dbsession.flush()` dipanggil setelah `add()` supaya nilai `id` hasil
  autoincrement PostgreSQL langsung tersedia pada respons.
- Seeding bersifat _idempotent_: menjalankan
  `initialize_db` berulang tidak menggandakan data.
