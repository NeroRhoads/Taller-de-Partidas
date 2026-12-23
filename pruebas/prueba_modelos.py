"""python pruebas/prueba_modelos.py (un zip solo de autos se suma sin tocar la ropa)"""
import json
import pathlib
import sys
import tempfile
import unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'python'))
import taller as T


class Pruebas(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.n, self.a = (pathlib.Path(self.tmp.name) / x for x in ('nueva', 'actual'))
        self.ropa = {'format': 'x', 'garments': [{'file': 'wardrobe/ñ.glb'}], 'garments_by_item': {'a': 1.25}}
        self.pon(self.a, self.ropa, {'wardrobe/ropa.glb': b'ropa'})

    def tearDown(self):
        self.tmp.cleanup()

    def pon(self, d, m, archivos):
        for k, v in archivos.items():
            (d / k).parent.mkdir(parents=True, exist_ok=True)
            (d / k).write_bytes(v)
        d.mkdir(exist_ok=True)
        (d / 'manifest.json').write_text(json.dumps(m), 'utf-8')

    def autos(self, **k):
        return {'garments': [], 'vehicles': {h: {'display_name': h, 'body': [{'file': 'vehicles/%s.glb' % h, 'bytes': n}]} for h, n in k.items()}}

    def lista(self):
        return json.loads((self.a / 'manifest.json').read_text('utf-8'))

    def suma(self):
        return T.sumar_autos(str(self.n), str(self.a))

    def test_suma_y_conserva_la_ropa(self):
        self.pon(self.n, self.autos(uno=3, dos=4), {'vehicles/uno.glb': b'123', 'vehicles/dos.glb': b'1234'})
        self.assertEqual(self.suma(), 2)
        self.pon(self.n, self.autos(dos=2, tres=1), {'vehicles/dos.glb': b'12', 'vehicles/tres.glb': b'1'})
        self.assertEqual(self.suma(), 2)
        m = self.lista()
        self.assertEqual(sorted(m.pop('vehicles')), ['dos', 'tres', 'uno'])
        self.assertEqual(m, self.ropa)
        self.assertEqual((self.a / 'wardrobe/ropa.glb').read_bytes(), b'ropa')
        self.assertEqual((self.a / 'vehicles/dos.glb').read_bytes(), b'12')

    def test_zip_completo_no_se_suma(self):
        self.pon(self.n, {**self.ropa, **self.autos(uno=1), 'garments': [{'file': 'x'}]}, {'vehicles/uno.glb': b'1'})
        self.assertEqual(self.suma(), 0)
        self.assertEqual(self.lista(), self.ropa)

    def test_incompleto_o_ruta_rara_no_cambia_nada(self):
        self.pon(self.n, self.autos(uno=9), {'vehicles/uno.glb': b'1'})
        self.assertRaises(ValueError, self.suma)
        m = self.autos(uno=4)
        m['vehicles']['uno']['body'][0]['file'] = '../actual/wardrobe/ropa.glb'
        self.pon(self.n, m, {})
        self.assertRaises(ValueError, self.suma)
        self.assertEqual(self.lista(), self.ropa)
        self.assertFalse((self.a / 'vehicles').exists())

    def test_sin_modelos_previos_avisa(self):
        self.pon(self.n, self.autos(uno=1), {'vehicles/uno.glb': b'1'})
        (self.a / 'manifest.json').unlink()
        self.assertRaises(ValueError, self.suma)


if __name__ == '__main__':
    unittest.main()
