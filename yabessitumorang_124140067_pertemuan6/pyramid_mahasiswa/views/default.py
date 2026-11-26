from pyramid.view import view_config

API_INDEX = {
    'application': 'pyramid_mahasiswa',
    'description': (
        'RESTful API Manajemen Data Mahasiswa dan Matakuliah '
        'menggunakan Pyramid + SQLAlchemy + PostgreSQL'
    ),
    'endpoints': {
        'mahasiswa': {
            'GET /api/mahasiswa': 'Daftar seluruh mahasiswa',
            'GET /api/mahasiswa/{id}': 'Detail satu mahasiswa',
            'POST /api/mahasiswa': 'Tambah mahasiswa baru',
            'PUT /api/mahasiswa/{id}': 'Ubah data mahasiswa',
            'DELETE /api/mahasiswa/{id}': 'Hapus mahasiswa',
        },
        'matakuliah': {
            'GET /api/matakuliah': 'Daftar seluruh mata kuliah',
            'GET /api/matakuliah/{id}': 'Detail satu mata kuliah',
            'POST /api/matakuliah': 'Tambah mata kuliah baru',
            'PUT /api/matakuliah/{id}': 'Ubah data mata kuliah',
            'DELETE /api/matakuliah/{id}': 'Hapus mata kuliah',
        },
    },
    'api_console': '/static/api-console.html',
}


@view_config(route_name='home', renderer='json')
def home_view(request):
    """Halaman utama berisi ringkasan endpoint REST API."""
    return API_INDEX
