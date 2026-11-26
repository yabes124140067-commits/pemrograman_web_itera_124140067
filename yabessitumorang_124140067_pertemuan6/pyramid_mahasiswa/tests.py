import datetime
import unittest

import transaction
from pyramid import testing

from pyramid_mahasiswa.models import (
    get_engine,
    get_session_factory,
    get_tm_session,
    Mahasiswa,
    Matakuliah,
)
from pyramid_mahasiswa.models.meta import Base
from pyramid_mahasiswa.views import mahasiswa as mahasiswa_views
from pyramid_mahasiswa.views import matakuliah as matakuliah_views


class BaseTest(unittest.TestCase):
    def setUp(self):
        self.config = testing.setUp(settings={
            'sqlalchemy.url': 'sqlite:///:memory:',
        })
        self.config.include('pyramid_mahasiswa.models')
        settings = self.config.get_settings()

        self.engine = get_engine(settings)
        session_factory = get_session_factory(self.engine)
        self.session = get_tm_session(session_factory, transaction.manager)
        Base.metadata.create_all(self.engine)

    def tearDown(self):
        testing.tearDown()
        transaction.abort()
        Base.metadata.drop_all(self.engine)

    def dummy_request(self, **kwargs):
        kwargs.setdefault('dbsession', self.session)
        return testing.DummyRequest(**kwargs)


class TestMahasiswaViews(BaseTest):
    def setUp(self):
        super().setUp()
        self.session.add(Mahasiswa(
            nim='12345',
            nama='Budi Santoso',
            jurusan='Teknik Informatika',
            tanggal_lahir=datetime.date(2000, 5, 15),
            alamat='Jl. Merdeka No. 123, Bandung',
        ))
        self.session.flush()

    def test_list(self):
        request = self.dummy_request()
        result = mahasiswa_views.mahasiswa_list(request)
        self.assertEqual(len(result['mahasiswas']), 1)
        self.assertEqual(result['mahasiswas'][0]['nim'], '12345')

    def test_detail(self):
        request = self.dummy_request(matchdict={'id': '1'})
        result = mahasiswa_views.mahasiswa_detail(request)
        self.assertEqual(result['mahasiswa']['nama'], 'Budi Santoso')
        self.assertEqual(result['mahasiswa']['tanggal_lahir'], '2000-05-15')

    def test_detail_not_found(self):
        request = self.dummy_request(matchdict={'id': '999'})
        result = mahasiswa_views.mahasiswa_detail(request)
        self.assertEqual(result.status_int, 404)

    def test_add(self):
        request = self.dummy_request(json_body={
            'nim': '67890',
            'nama': 'Ahmad Fadli',
            'jurusan': 'Teknik Elektro',
            'tanggal_lahir': '2001-11-05',
            'alamat': 'Jl. Mawar No. 10, Surabaya',
        })
        result = mahasiswa_views.mahasiswa_add(request)
        self.assertTrue(result['success'])
        self.assertEqual(result['mahasiswa']['nim'], '67890')
        self.assertEqual(
            self.session.query(Mahasiswa).filter_by(nim='67890').count(), 1)

    def test_add_missing_field(self):
        request = self.dummy_request(json_body={
            'nama': 'Mahasiswa Tanpa NIM',
            'jurusan': 'Informatika',
        })
        result = mahasiswa_views.mahasiswa_add(request)
        self.assertEqual(result.status_int, 400)

    def test_add_invalid_date(self):
        request = self.dummy_request(json_body={
            'nim': '11111',
            'nama': 'Tanggal Salah',
            'jurusan': 'Informatika',
            'tanggal_lahir': '05-11-2001',
        })
        result = mahasiswa_views.mahasiswa_add(request)
        self.assertEqual(result.status_int, 400)

    def test_update(self):
        request = self.dummy_request(
            matchdict={'id': '1'},
            json_body={
                'jurusan': 'Informatika Medis',
                'alamat': 'Jl. Dipati Ukur No. 88, Bandung',
            },
        )
        result = mahasiswa_views.mahasiswa_update(request)
        self.assertTrue(result['success'])
        self.assertEqual(result['mahasiswa']['jurusan'], 'Informatika Medis')
        self.assertEqual(result['mahasiswa']['nim'], '12345')

    def test_delete(self):
        request = self.dummy_request(matchdict={'id': '1'})
        result = mahasiswa_views.mahasiswa_delete(request)
        self.assertTrue(result['success'])
        self.assertEqual(self.session.query(Mahasiswa).count(), 0)

    def test_delete_not_found(self):
        request = self.dummy_request(matchdict={'id': '999'})
        result = mahasiswa_views.mahasiswa_delete(request)
        self.assertEqual(result.status_int, 404)


class TestMatakuliahViews(BaseTest):
    def setUp(self):
        super().setUp()
        self.session.add(Matakuliah(
            kode_mk='IF2110',
            nama_mk='Pemrograman Web',
            sks=3,
            semester=3,
        ))
        self.session.flush()

    def test_list(self):
        request = self.dummy_request()
        result = matakuliah_views.matakuliah_list(request)
        self.assertEqual(len(result['matakuliahs']), 1)
        self.assertEqual(result['matakuliahs'][0]['kode_mk'], 'IF2110')

    def test_detail(self):
        request = self.dummy_request(matchdict={'id': '1'})
        result = matakuliah_views.matakuliah_detail(request)
        self.assertEqual(result['matakuliah']['nama_mk'], 'Pemrograman Web')
        self.assertEqual(result['matakuliah']['sks'], 3)

    def test_detail_not_found(self):
        request = self.dummy_request(matchdict={'id': '999'})
        result = matakuliah_views.matakuliah_detail(request)
        self.assertEqual(result.status_int, 404)

    def test_add(self):
        request = self.dummy_request(json_body={
            'kode_mk': 'IF3140',
            'nama_mk': 'Basis Data',
            'sks': 3,
            'semester': 5,
        })
        result = matakuliah_views.matakuliah_add(request)
        self.assertTrue(result['success'])
        self.assertEqual(result['matakuliah']['kode_mk'], 'IF3140')

    def test_add_missing_field(self):
        request = self.dummy_request(json_body={
            'kode_mk': 'IF9999',
            'nama_mk': 'Tanpa SKS',
        })
        result = matakuliah_views.matakuliah_add(request)
        self.assertEqual(result.status_int, 400)

    def test_add_invalid_sks(self):
        request = self.dummy_request(json_body={
            'kode_mk': 'IF9999',
            'nama_mk': 'SKS Nol',
            'sks': 0,
            'semester': 3,
        })
        result = matakuliah_views.matakuliah_add(request)
        self.assertEqual(result.status_int, 400)

    def test_update(self):
        request = self.dummy_request(
            matchdict={'id': '1'},
            json_body={'nama_mk': 'Pemrograman Web Lanjut', 'sks': 4},
        )
        result = matakuliah_views.matakuliah_update(request)
        self.assertTrue(result['success'])
        self.assertEqual(result['matakuliah']['sks'], 4)
        self.assertEqual(result['matakuliah']['kode_mk'], 'IF2110')

    def test_delete(self):
        request = self.dummy_request(matchdict={'id': '1'})
        result = matakuliah_views.matakuliah_delete(request)
        self.assertTrue(result['success'])
        self.assertEqual(self.session.query(Matakuliah).count(), 0)

    def test_delete_not_found(self):
        request = self.dummy_request(matchdict={'id': '999'})
        result = matakuliah_views.matakuliah_delete(request)
        self.assertEqual(result.status_int, 404)
