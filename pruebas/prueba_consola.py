"""python -m unittest pruebas/prueba_consola.py (no usa red ni consola)"""
import pathlib
import sys
import tempfile
import types
import unittest
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parent.parent / 'python')]
import consola as C
from ps5_falsa import Consola

B = '/user/home/1a2b3c4d/savedata_prospero/PPSA38500/'
R = B + 'sdimg_SAVEDATASARC0000'
VIEJA, NUEVA = b'vieja' * 50000, b'nueva' * 50000


class Pruebas(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        C.app = types.SimpleNamespace(DATA=pathlib.Path(self.tmp.name))
        self.ps5 = Consola({R: VIEJA, B + 'sdimg_sce_sdmemory': b'auto', B + 'sdimg_SAVEDATAPlayer': b'x',
                            '/user/home/1a2b3c4d/savedata_prospero/PPSA99999/sdimg_SAVEDATASARC0000': b'otro', '/user/home/ffff/a': b''})
        self.a = C.Administrador('127.0.0.1', self.ps5.puerto, 5)

    def tearDown(self):
        self.ps5.cerrar()
        self.tmp.cleanup()

    def falla(self, codigo, fn, *a):
        with self.assertRaises(C.Falla) as c:
            fn(*a)
        self.assertEqual(c.exception.codigo, codigo)

    def test_lista_solo_la_historia(self):
        self.assertEqual({p['nombre'] for p in self.a.partidas({'PPSA38500'})}, {'sdimg_SAVEDATASARC0000', 'sdimg_sce_sdmemory'})
        self.assertEqual(len(self.a.partidas({'PPSA38500'})), 2)

    def test_reemplaza_con_respaldo(self):
        i = C.reemplazar(self.a, R, NUEVA, C.huella(VIEJA))
        self.assertEqual(self.ps5.archivos[R], NUEVA)
        self.assertEqual((C._respaldos() / i / 'sdimg_SAVEDATASARC0000').read_bytes(), VIEJA)
        self.assertEqual([r['id'] for r in C.lista_respaldos()], [i])

    def test_no_pisa_un_avance(self):
        self.falla('cambio_en_consola', C.reemplazar, self.a, R, NUEVA, C.huella(b'otra'))
        self.assertEqual((self.ps5.archivos[R], self.ps5.subidas), (VIEJA, 0))

    def test_sin_respaldo_no_sube(self):
        (C.app.DATA / 'respaldos-ps5').write_text('estorba')
        self.falla('respaldo', C.reemplazar, self.a, R, NUEVA, C.huella(VIEJA))
        self.assertEqual(self.ps5.subidas, 0)

    def test_corte_antes_de_terminar(self):
        self.ps5.falla = 'corta_antes'
        self.falla('incompleto', C.reemplazar, self.a, R, NUEVA, C.huella(VIEJA))
        self.assertEqual(self.ps5.archivos[R], VIEJA)

    def test_corte_despues_de_terminar(self):
        self.ps5.falla = 'corta_despues'
        C.reemplazar(self.a, R, NUEVA, C.huella(VIEJA))
        self.assertEqual(self.ps5.archivos[R], NUEVA)

    def test_queda_distinta(self):
        self.ps5.falla = 'corrompe'
        self.falla('no_coincide', C.reemplazar, self.a, R, NUEVA, C.huella(VIEJA))
        self.assertEqual(len(C.lista_respaldos()), 1)

    def test_rechaza_ocupada_y_bajada_cortada(self):
        self.ps5.falla = 'rechaza'
        self.falla('rechazado', C.reemplazar, self.a, R, NUEVA, C.huella(VIEJA))
        self.ps5.falla = 'ocupada'
        self.falla('ocupada', self.a.listar, '/user/home')
        self.ps5.falla = 'corta_bajada'
        self.falla('incompleto', self.a.bajar, R)

    def test_solo_partidas(self):
        for r in ('/system/x', B + 'sdimg_SAVEDATAPlayer', B + '../x', B + 'sdimg_SAVEDATASARC0015', R + '\n'):
            self.falla('ruta', self.a.subir, r, b'x')
            self.falla('ruta', self.a.bajar, r)

    def test_apagada(self):
        self.ps5.cerrar()
        self.falla('sin_conexion', C.Administrador('127.0.0.1', self.ps5.puerto, 2).listar, '/user/home')
        self.ps5 = Consola({})


if __name__ == '__main__':
    unittest.main()
