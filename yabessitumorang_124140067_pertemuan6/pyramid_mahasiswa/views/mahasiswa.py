import datetime

from pyramid.view import view_config
from pyramid.httpexceptions import (
    HTTPNotFound,
    HTTPBadRequest,
)

from ..models import Mahasiswa


def _parse_id(request):
    """Mengubah parameter URL ``{id}`` menjadi integer.

    Mengembalikan ``None`` bila nilainya bukan angka.
    """
    try:
        return int(request.matchdict['id'])
    except (TypeError, ValueError):
        return None


def _parse_tanggal(value):
    """Mengubah string ISO ``YYYY-MM-DD`` menjadi objek ``date``.

    Mengembalikan ``None`` bila nilai kosong dan melempar ``ValueError``
    bila format tanggal tidak valid.
    """
    if not value:
        return None
    return datetime.date.fromisoformat(value)


# 1. READ ALL: Menampilkan daftar seluruh mahasiswa
@view_config(route_name='mahasiswa_list', renderer='json')
def mahasiswa_list(request):
    """View untuk mengambil semua data mahasiswa."""
    mahasiswas = (
        request.dbsession.query(Mahasiswa)
        .order_by(Mahasiswa.id.asc())
        .all()
    )
    return {'mahasiswas': [m.to_dict() for m in mahasiswas]}


# 2. READ ONE: Menampilkan detail satu mahasiswa berdasarkan ID
@view_config(route_name='mahasiswa_detail', renderer='json')
def mahasiswa_detail(request):
    """View untuk melihat detail satu mahasiswa berdasarkan ID di URL."""
    mahasiswa_id = _parse_id(request)
    mahasiswa = (
        request.dbsession.query(Mahasiswa)
        .filter_by(id=mahasiswa_id)
        .first()
    )

    if mahasiswa is None:
        return HTTPNotFound(json_body={
            'error': 'Mahasiswa dengan ID {} tidak ditemukan'.format(
                request.matchdict['id']),
        })

    return {'mahasiswa': mahasiswa.to_dict()}


# 3. CREATE: Menambahkan data mahasiswa baru
@view_config(
    route_name='mahasiswa_add', request_method='POST', renderer='json')
def mahasiswa_add(request):
    """View untuk menambahkan mahasiswa baru dari payload JSON."""
    try:
        json_data = request.json_body
    except ValueError:
        return HTTPBadRequest(json_body={'error': 'Payload JSON tidak valid'})

    # Validasi field wajib
    required_fields = ['nim', 'nama', 'jurusan']
    for field in required_fields:
        if not json_data.get(field):
            return HTTPBadRequest(
                json_body={'error': 'Field {} wajib diisi!'.format(field)})

    # Validasi dan konversi format tanggal ISO YYYY-MM-DD
    try:
        tanggal_lahir = _parse_tanggal(json_data.get('tanggal_lahir'))
    except ValueError:
        return HTTPBadRequest(json_body={
            'error': 'Format tanggal lahir tidak valid. '
                     'Gunakan format YYYY-MM-DD',
        })

    dbsession = request.dbsession

    # NIM bersifat unik, cegah duplikasi sebelum INSERT dijalankan
    if dbsession.query(Mahasiswa).filter_by(
            nim=json_data['nim']).first():
        return HTTPBadRequest(json_body={
            'error': 'NIM {} sudah terdaftar'.format(json_data['nim']),
        })

    mahasiswa = Mahasiswa(
        nim=json_data['nim'],
        nama=json_data['nama'],
        jurusan=json_data['jurusan'],
        tanggal_lahir=tanggal_lahir,
        alamat=json_data.get('alamat'),
    )

    dbsession.add(mahasiswa)
    # Flush agar nilai primary key hasil autoincrement langsung terisi
    dbsession.flush()

    return {'success': True, 'mahasiswa': mahasiswa.to_dict()}


# 4. UPDATE: Mengubah data mahasiswa yang sudah ada
@view_config(
    route_name='mahasiswa_update', request_method='PUT', renderer='json')
def mahasiswa_update(request):
    """View untuk mengupdate data mahasiswa berdasarkan ID."""
    mahasiswa_id = _parse_id(request)
    dbsession = request.dbsession

    mahasiswa = dbsession.query(Mahasiswa).filter_by(id=mahasiswa_id).first()
    if mahasiswa is None:
        return HTTPNotFound(json_body={
            'error': 'Mahasiswa dengan ID {} tidak ditemukan'.format(
                request.matchdict['id']),
        })

    try:
        json_data = request.json_body
    except ValueError:
        return HTTPBadRequest(json_body={'error': 'Payload JSON tidak valid'})

    if 'nim' in json_data and json_data['nim'] != mahasiswa.nim:
        duplikat = (
            dbsession.query(Mahasiswa)
            .filter_by(nim=json_data['nim'])
            .first()
        )
        if duplikat is not None:
            return HTTPBadRequest(json_body={
                'error': 'NIM {} sudah terdaftar'.format(json_data['nim']),
            })
        mahasiswa.nim = json_data['nim']

    if 'nama' in json_data:
        mahasiswa.nama = json_data['nama']
    if 'jurusan' in json_data:
        mahasiswa.jurusan = json_data['jurusan']
    if 'alamat' in json_data:
        mahasiswa.alamat = json_data['alamat']

    if 'tanggal_lahir' in json_data:
        try:
            mahasiswa.tanggal_lahir = _parse_tanggal(
                json_data['tanggal_lahir'])
        except ValueError:
            return HTTPBadRequest(json_body={
                'error': 'Format tanggal lahir tidak valid. '
                         'Gunakan format YYYY-MM-DD',
            })

    return {'success': True, 'mahasiswa': mahasiswa.to_dict()}


# 5. DELETE: Menghapus data mahasiswa
@view_config(
    route_name='mahasiswa_delete', request_method='DELETE', renderer='json')
def mahasiswa_delete(request):
    """View untuk menghapus mahasiswa berdasarkan ID."""
    mahasiswa_id = _parse_id(request)
    dbsession = request.dbsession

    mahasiswa = dbsession.query(Mahasiswa).filter_by(id=mahasiswa_id).first()
    if mahasiswa is None:
        return HTTPNotFound(json_body={
            'error': 'Mahasiswa dengan ID {} tidak ditemukan'.format(
                request.matchdict['id']),
        })

    dbsession.delete(mahasiswa)

    return {
        'success': True,
        'message': 'Mahasiswa dengan ID {} berhasil dihapus'.format(
            mahasiswa_id),
    }
