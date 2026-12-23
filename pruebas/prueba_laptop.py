"""python pruebas/prueba_laptop.py (receptor de la laptop y cola del teléfono, solo dentro de este equipo)"""
import http.client
import pathlib
import sys
import tempfile
import threading
import unittest
R = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(R / 'python'), str(R / 'laptop')]
import laptop as T
import recibir as L

COD = 'ABCDEFGH2345'


class Pruebas(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.tel, self.lap = pathlib.Path(self.tmp.name, 'tel'), pathlib.Path(self.tmp.name, 'lap')
        self.tel.mkdir(); self.lap.mkdir()
        T.DATOS = self.tel
        self.srv = None
        self.prende()

    def prende(self, puerto=0):
        self.srv = L.servidor(self.lap, COD, puerto, '127.0.0.1', lambda t: None)
        self.puerto = self.srv.server_port
        threading.Thread(target=self.srv.serve_forever, args=(.05,), daemon=True).start()

    def apaga(self):
        if self.srv:
            self.srv.shutdown(); self.srv.server_close(); self.srv = None

    def tearDown(self):
        self.apaga()
        self.tmp.cleanup()

    def conecta(self, codigo='abcd-efgh-2345'):
        return T.conectar({'host': '127.0.0.1:%d' % self.puerto, 'codigo': codigo})

    def archivos(self):
        return {p.relative_to(self.lap).as_posix().split('_', 2)[2]: p.read_bytes() for p in self.lap.rglob('*') if p.is_file()}

    def test_manda_y_vacia_la_cola(self):
        self.conecta()
        T.encolar('consola', 'sdimg_SAVEDATASARC0000', b'c' * 1000000)
        T.encolar('abierta', 'SARC0000', b'a' * 1500000)
        self.assertEqual(T.enviar()['pendientes'], 0)
        self.assertEqual(self.archivos(), {'consola/sdimg_SAVEDATASARC0000': b'c' * 1000000, 'abierta/SARC0000': b'a' * 1500000})

    def test_notas_solo_al_pedirlo_y_aparte_de_las_copias(self):
        def falla(codigo, b={'texto': 'hola'}):
            with self.assertRaises(T.FallaLaptop) as c: T.notas(b)
            self.assertEqual(c.exception.codigo, codigo)
            self.assertIn(codigo, T.MENSAJES)
        falla('notas_sin_laptop')
        self.conecta()
        for malo in ({}, {'texto': ' '}, {'texto': 5}, {'texto': 'x' * 40001}): falla('notas_datos', malo)
        T.notas({'texto': 'pantalón: ¿sí? ✓'})
        self.assertEqual(T.notas_laptop(), {'conectada': True})
        self.assertEqual(self.archivos(), {'notas/notas.txt': 'pantalón: ¿sí? ✓'.encode()})
        antes, viejo = dict(T.ultimo), L.MOMENTOS
        L.MOMENTOS = {k: v for k, v in viejo.items() if k != 'notas'}       # un receptor de antes
        try: falla('notas_receptor')
        finally: L.MOMENTOS = viejo
        self.apaga()
        falla('laptop_sin_conexion')
        self.assertEqual(T.notas_laptop(), {'conectada': False})
        self.assertEqual((T.ultimo, T.estado()['pendientes']), (antes, 0))      # no cuenta como copia ni como falla
        T.encolar('abierta', 'SARC0000', b'a')
        self.prende(self.puerto)
        self.assertEqual(T.enviar()['pendientes'], 0)
        self.assertEqual(self.archivos(), {'notas/notas.txt': 'pantalón: ¿sí? ✓'.encode(), 'abierta/SARC0000': b'a'})     # lo fallido no se manda solo

    def test_rechazo_grande_llega_con_su_motivo(self):
        self.conecta(); viejo = L.MOMENTOS
        L.MOMENTOS = {k: v for k, v in viejo.items() if k != 'notas'}
        try:
            for _ in range(40):
                with self.assertRaises(T.FallaLaptop) as c: T.notas({'texto': 'x' * 40000})
                self.assertEqual(c.exception.codigo, 'notas_receptor')
        finally: L.MOMENTOS = viejo

    def test_laptop_apagada_espera_y_luego_llega(self):
        self.conecta()
        self.apaga()
        T.encolar('editada', 'SARC0000', b'x')
        e = T.enviar()
        self.assertEqual((e['pendientes'], e['ok']), (1, False))
        self.prende(self.puerto)
        self.assertEqual(T.enviar()['pendientes'], 0)
        self.assertEqual(self.archivos(), {'editada/SARC0000': b'x'})

    def test_codigo_malo(self):
        with self.assertRaises(T.FallaLaptop) as c:
            self.conecta('ZZZZ-ZZZZ-ZZZZ')
        self.assertEqual(c.exception.codigo, 'laptop_codigo')
        self.assertFalse(T.estado()['activa'])

    def test_solo_red_de_casa(self):
        for h in ('8.8.8.8', 'ejemplo.com', '', '127.0.0.1:99999'):
            with self.assertRaises(T.FallaLaptop) as c:
                T.conectar({'host': h, 'codigo': COD})
            self.assertEqual(c.exception.codigo, 'laptop_datos')

    def test_sin_configurar_no_guarda_nada(self):
        T.encolar('abierta', 'SARC0000', b'x')
        self.assertEqual(T.estado()['pendientes'], 0)

    def test_no_pisa_y_no_duplica(self):
        f = '2026-12-22_10-00-00'
        L.guardar(self.lap, f, 'editada', 'SARC0000', b'1')
        self.assertFalse(L.guardar(self.lap, f, 'editada', 'SARC0000', b'1')[1])
        L.guardar(self.lap, f, 'editada', 'SARC0000', b'2')
        self.assertEqual(self.archivos(), {'editada/SARC0000': b'1', 'editada-2/SARC0000': b'2'})

    def manda(self, nombre, codigo=COD, huella=None):
        d, f = b'hola', '2026-12-22_10-00-00'
        h = huella or L.hashlib.sha256(d).hexdigest()
        c = http.client.HTTPConnection('127.0.0.1', self.puerto, timeout=5)
        c.request('POST', '/copia', d, {'X-Taller-Fecha': f, 'X-Taller-Momento': 'editada', 'X-Taller-Nombre': nombre, 'X-Taller-Huella': h,
                                        'X-Taller-Firma': L.firma(codigo, 'copia', f, 'editada', nombre, h, '4')})
        e = c.getresponse().status
        c.close()
        return e

    def test_rechaza_lo_raro(self):
        self.assertEqual(self.manda('../../malo.exe'), 400)
        self.assertEqual(self.manda('SARC0000', 'OTROCODIGO22'), 403)
        self.assertEqual(self.manda('SARC0000', huella='0' * 64), 422)
        self.assertEqual(self.archivos(), {})
        self.assertEqual(self.manda('SARC0000'), 200)

    def test_olvidar(self):
        self.conecta()
        T.encolar('abierta', 'SARC0000', b'x')
        T.olvidar()
        self.assertEqual((T.estado()['activa'], T.estado()['pendientes']), (False, 0))


if __name__ == '__main__':
    unittest.main()
