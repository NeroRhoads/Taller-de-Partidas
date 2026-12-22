# Taller de Partidas (Android)

**Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)**

Es una versión modificada de Save Garage para Android, **no la oficial**, y NotHGM no la hace, no la revisa ni le da soporte.
Si te sirve, apoya al autor original: https://savegarage.dev/support

## Qué cambia respecto al original

- Corre el motor de Save Garage dentro del teléfono (Python con Chaquopy) y muestra su página en un WebView.
- Usa los modos para teléfono que ya trae el motor: sin procesos, sin curl, sin psutil y con los puertos de
  Transferencia de datos movidos a 41004-41006 (Android no deja usar los menores a 1024).
- Tu propia PS5 con jailbreak (helper de GarlicTransfer) puede hacer también el descifrado y el cifrado.
- Solo se conecta a la red de casa y al archivo público de claves (raw.githubusercontent.com). No usa GarlicSaves,
  savegarage.dev ni el aviso de versiones nuevas.
- Nombre, logo e ícono propios; en español de inicio.
- **Practicar sin consola:** abre una partida inventada (`practica/SARC0001`) con sus propios datos y sin red.
- **Modelos 3D del usuario:** la app los importa de un zip con `manifest.json`. Ningún modelo se incluye en este repo ni
  en el APK, porque son material del juego.

El código de Save Garage no está en este repo: el workflow lo descarga en una versión fija (`SG_COMMIT`),
`herramientas/adaptar.py` le aplica los cambios y lo mete en el APK. El arranque y los límites de red están en
`python/taller.py`.

## Licencia

GNU GPL v3 con los términos adicionales del archivo NOTICE de Save Garage, que va incluido en la app.
