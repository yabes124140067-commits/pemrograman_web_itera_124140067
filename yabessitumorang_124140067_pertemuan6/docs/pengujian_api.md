# Bukti Pengujian REST API

Seluruh perintah di bawah ini dijalankan terhadap server `pserve` pada
`http://localhost:6543` dengan database PostgreSQL.

## A. Modul Mahasiswa

### A1. READ ALL - Daftar seluruh mahasiswa

```bash
curl -X GET http://localhost:6543/api/mahasiswa
```

**HTTP Status:** `200`

```json
{
  "mahasiswas": [
    {
      "id": 1,
      "nim": "12345",
      "nama": "Budi Santoso",
      "jurusan": "Teknik Informatika",
      "tanggal_lahir": "2000-05-15",
      "alamat": "Jl. Merdeka No. 123, Bandung"
    },
    {
      "id": 2,
      "nim": "54321",
      "nama": "Siti Aminah",
      "jurusan": "Sistem Informasi",
      "tanggal_lahir": "2001-08-22",
      "alamat": "Jl. Mawar No. 45, Jakarta"
    }
  ]
}
```

### A2. READ ONE - Detail mahasiswa ID 1

```bash
curl -X GET http://localhost:6543/api/mahasiswa/1
```

**HTTP Status:** `200`

```json
{
  "mahasiswa": {
    "id": 1,
    "nim": "12345",
    "nama": "Budi Santoso",
    "jurusan": "Teknik Informatika",
    "tanggal_lahir": "2000-05-15",
    "alamat": "Jl. Merdeka No. 123, Bandung"
  }
}
```

### A3. CREATE - Tambah mahasiswa baru

```bash
curl -X POST http://localhost:6543/api/mahasiswa \
  -H "Content-Type: application/json" \
  -d '{"nim": "67890", "nama": "Ahmad Fadli", "jurusan": "Teknik Elektro", "tanggal_lahir": "2001-11-05", "alamat": "Jl. Mawar No. 10, Surabaya"}'
```

**HTTP Status:** `200`

```json
{
  "success": true,
  "mahasiswa": {
    "id": 3,
    "nim": "67890",
    "nama": "Ahmad Fadli",
    "jurusan": "Teknik Elektro",
    "tanggal_lahir": "2001-11-05",
    "alamat": "Jl. Mawar No. 10, Surabaya"
  }
}
```

### A4. VALIDASI 400 - Field nim tidak dikirim

```bash
curl -X POST http://localhost:6543/api/mahasiswa \
  -H "Content-Type: application/json" \
  -d '{"nama": "Mahasiswa Tanpa NIM", "jurusan": "Informatika"}'
```

**HTTP Status:** `400`

```json
{
  "error": "Field nim wajib diisi!"
}
```

### A5. UPDATE - Ubah jurusan dan alamat mahasiswa ID 1

```bash
curl -X PUT http://localhost:6543/api/mahasiswa/1 \
  -H "Content-Type: application/json" \
  -d '{"jurusan": "Informatika Medis", "alamat": "Jl. Dipati Ukur No. 88, Bandung"}'
```

**HTTP Status:** `200`

```json
{
  "success": true,
  "mahasiswa": {
    "id": 1,
    "nim": "12345",
    "nama": "Budi Santoso",
    "jurusan": "Informatika Medis",
    "tanggal_lahir": "2000-05-15",
    "alamat": "Jl. Dipati Ukur No. 88, Bandung"
  }
}
```

### A6. DELETE - Hapus mahasiswa ID 3

```bash
curl -X DELETE http://localhost:6543/api/mahasiswa/3
```

**HTTP Status:** `200`

```json
{
  "success": true,
  "message": "Mahasiswa dengan ID 3 berhasil dihapus"
}
```

### A7. NOT FOUND 404 - Akses mahasiswa yang sudah dihapus

```bash
curl -X GET http://localhost:6543/api/mahasiswa/3
```

**HTTP Status:** `404`

```json
{
  "error": "Mahasiswa dengan ID 3 tidak ditemukan"
}
```

## B. Modul Matakuliah

### B1. READ ALL - Daftar seluruh mata kuliah

```bash
curl -X GET http://localhost:6543/api/matakuliah
```

**HTTP Status:** `200`

```json
{
  "matakuliahs": [
    {
      "id": 1,
      "kode_mk": "IF2110",
      "nama_mk": "Pemrograman Web",
      "sks": 3,
      "semester": 3
    },
    {
      "id": 2,
      "kode_mk": "IF3140",
      "nama_mk": "Basis Data",
      "sks": 3,
      "semester": 5
    },
    {
      "id": 3,
      "kode_mk": "IF3110",
      "nama_mk": "Jaringan Komputer",
      "sks": 4,
      "semester": 5
    }
  ]
}
```

### B2. READ ONE - Detail mata kuliah ID 1

```bash
curl -X GET http://localhost:6543/api/matakuliah/1
```

**HTTP Status:** `200`

```json
{
  "matakuliah": {
    "id": 1,
    "kode_mk": "IF2110",
    "nama_mk": "Pemrograman Web",
    "sks": 3,
    "semester": 3
  }
}
```

### B3. CREATE - Tambah mata kuliah baru

```bash
curl -X POST http://localhost:6543/api/matakuliah \
  -H "Content-Type: application/json" \
  -d '{"kode_mk": "IF4050", "nama_mk": "Kecerdasan Buatan", "sks": 3, "semester": 7}'
```

**HTTP Status:** `200`

```json
{
  "success": true,
  "matakuliah": {
    "id": 4,
    "kode_mk": "IF4050",
    "nama_mk": "Kecerdasan Buatan",
    "sks": 3,
    "semester": 7
  }
}
```

### B4. VALIDASI 400 - sks bernilai 0

```bash
curl -X POST http://localhost:6543/api/matakuliah \
  -H "Content-Type: application/json" \
  -d '{"kode_mk": "IF9999", "nama_mk": "SKS Tidak Valid", "sks": 0, "semester": 3}'
```

**HTTP Status:** `400`

```json
{
  "error": "Field sks wajib diisi!"
}
```

### B5. UPDATE - Ubah nama dan sks mata kuliah ID 1

```bash
curl -X PUT http://localhost:6543/api/matakuliah/1 \
  -H "Content-Type: application/json" \
  -d '{"nama_mk": "Pemrograman Web Lanjut", "sks": 4}'
```

**HTTP Status:** `200`

```json
{
  "success": true,
  "matakuliah": {
    "id": 1,
    "kode_mk": "IF2110",
    "nama_mk": "Pemrograman Web Lanjut",
    "sks": 4,
    "semester": 3
  }
}
```

### B6. DELETE - Hapus mata kuliah ID 4

```bash
curl -X DELETE http://localhost:6543/api/matakuliah/4
```

**HTTP Status:** `200`

```json
{
  "success": true,
  "message": "Matakuliah dengan ID 4 berhasil dihapus"
}
```

### B7. NOT FOUND 404 - Akses mata kuliah yang sudah dihapus

```bash
curl -X GET http://localhost:6543/api/matakuliah/4
```

**HTTP Status:** `404`

```json
{
  "error": "Matakuliah dengan ID 4 tidak ditemukan"
}
```
