from pyramid.view import view_config
from pyramid.httpexceptions import (
    HTTPNotFound,
    HTTPBadRequest,
)

from ..models import Matakuliah

REQUIRED_FIELDS = ['kode_mk', 'nama_mk', 'sks', 'semester']


def _parse_id(request):
    """Mengubah parameter URL ``{id}`` menjadi integer."""
    try:
        return int(request.matchdict['id'])
    except (TypeError, ValueError):
        return None


def _to_positive_int(value):
    """Mengubah nilai menjadi integer > 0.

    Melempar ``ValueError`` bila nilai bukan bilangan bulat positif,
    sehingga kolom ``sks`` dan ``semester`` tidak menerima nilai nol
    atau negatif.
    """
    if isinstance(value, bool):
        raise ValueError
    if isinstance(value, int):
        number = value
    elif isinstance(value, str) and value.strip().isdigit():
        number = int(value)
    else:
        raise ValueError
    if number <= 0:
        raise ValueError
    return number


# 1. READ ALL: Menampilkan daftar seluruh mata kuliah
@view_config(route_name='matakuliah_list', renderer='json')
def matakuliah_list(request):
    """View untuk mengambil semua data mata kuliah."""
    matakuliahs = (
        request.dbsession.query(Matakuliah)
        .order_by(Matakuliah.id.asc())
        .all()
    )
    return {'matakuliahs': [mk.to_dict() for mk in matakuliahs]}


# 2. READ ONE: Menampilkan detail satu mata kuliah berdasarkan ID
@view_config(route_name='matakuliah_detail', renderer='json')
def matakuliah_detail(request):
    """View untuk melihat detail satu mata kuliah berdasarkan ID di URL."""
    matakuliah_id = _parse_id(request)
    matakuliah = (
        request.dbsession.query(Matakuliah)
        .filter_by(id=matakuliah_id)
        .first()
    )

    if matakuliah is None:
        return HTTPNotFound(json_body={
            'error': 'Matakuliah dengan ID {} tidak ditemukan'.format(
                request.matchdict['id']),
        })

    return {'matakuliah': matakuliah.to_dict()}


# 3. CREATE: Menambahkan data mata kuliah baru
@view_config(
    route_name='matakuliah_add', request_method='POST', renderer='json')
def matakuliah_add(request):
    """View untuk menambahkan mata kuliah baru dari payload JSON."""
    try:
        json_data = request.json_body
    except ValueError:
        return HTTPBadRequest(json_body={'error': 'Payload JSON tidak valid'})

    # Validasi field wajib
    for field in REQUIRED_FIELDS:
        if not json_data.get(field):
            return HTTPBadRequest(
                json_body={'error': 'Field {} wajib diisi!'.format(field)})

    # Validasi nilai sks dan semester (integer > 0)
    try:
        sks = _to_positive_int(json_data['sks'])
        semester = _to_positive_int(json_data['semester'])
    except ValueError:
        return HTTPBadRequest(json_body={
            'error': 'Field sks dan semester harus berupa '
                     'bilangan bulat lebih dari 0',
        })

    dbsession = request.dbsession

    # kode_mk bersifat unik, cegah duplikasi sebelum INSERT dijalankan
    if dbsession.query(Matakuliah).filter_by(
            kode_mk=json_data['kode_mk']).first():
        return HTTPBadRequest(json_body={
            'error': 'Kode matakuliah {} sudah terdaftar'.format(
                json_data['kode_mk']),
        })

    matakuliah = Matakuliah(
        kode_mk=json_data['kode_mk'],
        nama_mk=json_data['nama_mk'],
        sks=sks,
        semester=semester,
    )

    dbsession.add(matakuliah)
    # Flush agar nilai primary key hasil autoincrement langsung terisi
    dbsession.flush()

    return {'success': True, 'matakuliah': matakuliah.to_dict()}


# 4. UPDATE: Mengubah data mata kuliah yang sudah ada
@view_config(
    route_name='matakuliah_update', request_method='PUT', renderer='json')
def matakuliah_update(request):
    """View untuk mengupdate data mata kuliah berdasarkan ID."""
    matakuliah_id = _parse_id(request)
    dbsession = request.dbsession

    matakuliah = (
        dbsession.query(Matakuliah).filter_by(id=matakuliah_id).first()
    )
    if matakuliah is None:
        return HTTPNotFound(json_body={
            'error': 'Matakuliah dengan ID {} tidak ditemukan'.format(
                request.matchdict['id']),
        })

    try:
        json_data = request.json_body
    except ValueError:
        return HTTPBadRequest(json_body={'error': 'Payload JSON tidak valid'})

    if 'kode_mk' in json_data and json_data['kode_mk'] != matakuliah.kode_mk:
        duplikat = (
            dbsession.query(Matakuliah)
            .filter_by(kode_mk=json_data['kode_mk'])
            .first()
        )
        if duplikat is not None:
            return HTTPBadRequest(json_body={
                'error': 'Kode matakuliah {} sudah terdaftar'.format(
                    json_data['kode_mk']),
            })
        matakuliah.kode_mk = json_data['kode_mk']

    if 'nama_mk' in json_data:
        matakuliah.nama_mk = json_data['nama_mk']

    for field in ('sks', 'semester'):
        if field in json_data:
            try:
                setattr(matakuliah, field, _to_positive_int(json_data[field]))
            except ValueError:
                return HTTPBadRequest(json_body={
                    'error': 'Field {} harus berupa bilangan bulat '
                             'lebih dari 0'.format(field),
                })

    return {'success': True, 'matakuliah': matakuliah.to_dict()}


# 5. DELETE: Menghapus data mata kuliah
@view_config(
    route_name='matakuliah_delete', request_method='DELETE', renderer='json')
def matakuliah_delete(request):
    """View untuk menghapus mata kuliah berdasarkan ID."""
    matakuliah_id = _parse_id(request)
    dbsession = request.dbsession

    matakuliah = (
        dbsession.query(Matakuliah).filter_by(id=matakuliah_id).first()
    )
    if matakuliah is None:
        return HTTPNotFound(json_body={
            'error': 'Matakuliah dengan ID {} tidak ditemukan'.format(
                request.matchdict['id']),
        })

    dbsession.delete(matakuliah)

    return {
        'success': True,
        'message': 'Matakuliah dengan ID {} berhasil dihapus'.format(
            matakuliah_id),
    }
