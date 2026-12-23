"""python pruebas/prueba_practica.py (qué partida se copia al practicar)"""
import os
import pathlib
import sys
import tempfile
import types
import unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'python'))
import taller as T


class Pruebas(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.r = pathlib.Path(self.tmp.name)
        self.pr = self.r / 'datos-practica'
        (self.pr / 'decrypted-edits').mkdir(parents=True)
        self.abiertas, self.mala = [], False

        def abrir(nombre, datos, titulo, saved_at=None):
            if self.mala and nombre != 'SARC0001':
                raise ValueError('mala')
            self.abiertas.append((nombre, datos, titulo, saved_at))
        self.app = types.SimpleNamespace(DATA=self.pr, ENC_DIR='encrypted', SAVED_AT='saved-at.txt', enc_title=lambda e: None, open_decrypted=abrir)
        (self.r / 'sg/practica').mkdir(parents=True)
        (self.r / 'sg/practica/SARC0001').write_bytes(b'inventada')

    def tearDown(self):
        self.tmp.cleanup()

    def pon(self, ruta, datos, t):
        f = self.r / 'datos/decrypted-edits' / ruta
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(datos)
        os.utime(f, (t, t))

    def corre(self):
        return T.abrir_practica(self.app, self.r / 'sg', T.partida_propia(str(self.pr)))

    def test_sin_partida_usa_la_inventada(self):
        self.assertFalse(self.corre())
        self.assertEqual(self.abiertas[0][1], b'inventada')

    def test_usa_la_mas_reciente_y_editada_sin_tocarla(self):
        self.pon('a/dec/sdimg_SAVEDATASARC0000/SARC0000', b'vieja', 100)
        self.pon('b/dec/sdimg_SAVEDATASARC0002/SARC0002', b'original', 200)
        self.pon('b/edited/SARC0002', b'editada', 300)
        antes = {p: p.read_bytes() for p in (self.r / 'datos').rglob('*') if p.is_file()}
        self.assertTrue(self.corre())
        self.assertEqual(self.abiertas[0][:2], ('SARC0002', b'editada'))
        self.assertEqual(antes, {p: p.read_bytes() for p in (self.r / 'datos').rglob('*') if p.is_file()})

    def test_si_la_suya_no_abre_usa_la_inventada(self):
        self.pon('a/dec/x/SARC0000', b'rota', 100)
        self.mala = True
        self.assertFalse(self.corre())
        self.assertEqual(self.abiertas[0][1], b'inventada')

    def test_limpia_solo_practicas_sin_editar(self):
        (self.pr / 'decrypted-edits/uno/dec').mkdir(parents=True)
        (self.pr / 'decrypted-edits/dos/edited').mkdir(parents=True)
        self.pon('a/dec/x/SARC0000', b'x', 100)
        self.corre()
        self.assertEqual([p.name for p in (self.pr / 'decrypted-edits').iterdir()], ['dos'])
        self.assertTrue((self.r / 'datos/decrypted-edits/a').is_dir())

    def test_reabrir_la_que_se_elija(self):
        import threading
        import consola as C
        self.pon('a/dec/x/SARC0000', b'vieja', 100)
        self.pon('b/dec/x/SARC0002', b'nueva', 200)
        self.app.LOCK, self.app.STATE = threading.RLock(), {}
        antes, C.app = C.app, self.app
        self.addCleanup(setattr, C, 'app', antes)
        self.assertEqual([c['id'] for c in C.copias_para_practicar()], ['b', 'a'])
        C.practicar({'id': 'a'})
        self.assertEqual(self.abiertas[-1][:2], ('SARC0000', b'vieja'))
        for malo in ('../a', 'z', ''):
            with self.assertRaises(C.Falla):
                C.practicar({'id': malo})
        self.app.STATE['localEdit'] = True
        with self.assertRaises(C.Falla) as c:
            C.practicar({'id': 'b'})
        self.assertEqual((c.exception.codigo, len(self.abiertas)), ('abierta', 1))

    def test_en_modo_normal_no_busca(self):
        self.assertIsNone(T.partida_propia(str(self.r / 'datos')))


if __name__ == '__main__':
    unittest.main()
