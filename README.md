# Taller de Partidas (Android)

**Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)**

Editor de partidas del modo historia de GTA VI para Android. Trabaja directo entre el teléfono y tu propia PS5, por la red
de tu casa: sin root en el teléfono, sin cuentas y sin servidores de terceros.

Es una versión modificada de Save Garage, **no la oficial**. NotHGM no la hace, no la revisa ni le da soporte.
Si te sirve, apoya al autor original: https://savegarage.dev/support

## Qué necesitas

- Un teléfono Android en la misma red que la consola.
- Una PS5 con jailbreak y estos dos programas abiertos. Hay que abrirlos otra vez cada vez que se reinicia la consola:
  - [PS5 Web File Manager](https://github.com/owendswang/ps5-web-file-manager), para bajar y subir la partida (puerto 8888). Probado con la v1.17.
  - El asistente de [GarlicTransfer](https://github.com/earthonion/GarlicTransfer), para que tu consola descifre y cifre la partida (puertos 9022 y 9023).

El teléfono solo hace conexiones de salida hacia la consola (y hacia tu laptop, si activas las copias). Si usas VPN, permite en ella el acceso a la red local.

## Cómo se usa

1. Instala el APK de [Releases](../../releases/latest).
2. En **Mi PS5**, escribe la IP de la consola y toca **Revisar mi PS5**. Con las tres palomitas, toca **Continuar**.
3. Con GTA VI cerrado, toca **Buscar mis partidas** y elige una.
4. Haz tus cambios y toca **Guardar los cambios en esta partida**.
5. Vuelve a **Mi PS5**, confirma que el juego está cerrado y toca **Subir a mi PS5**.
6. Abre el juego y carga esa partida.

**Guarda aparte una copia de tus partidas originales.** Editar partidas puede dañarlas, y desinstalar la app borra los
respaldos que guarda dentro.

## Cómo cuida la partida

- Guarda un respaldo al bajarla y otro antes de reemplazarla. Se pueden restaurar desde la misma pantalla.
- Si la partida cambió en la consola desde que se bajó, no sube nada.
- Después de subirla, la vuelve a bajar y comprueba que quedó idéntica.
- Solo toca archivos de partidas de la historia de GTA VI.

## Copias automáticas en tu computadora (opcional)

La app puede mandar a tu computadora una copia de cada partida que bajas o subes, por la red de tu casa:

1. En la computadora, con Python instalado, corre `python laptop/recibir.py --carpeta respaldos`. La primera vez, Windows
   pregunta si lo permites en el Firewall; basta con redes privadas.
2. En la app, abre **Mi PS5 → Enviar copias a mi laptop** y escribe la dirección y el código que muestra esa ventana.

Cada copia queda en una carpeta con su fecha: `consola` (como estaba en la PS5, cifrada), `abierta` (descifrada, antes de
editar), `editada` (descifrada, con tus cambios) y `subida` (lo que se subió, cifrada). Si la computadora está apagada, las
copias esperan en el teléfono y se mandan después, con la app abierta. El receptor solo guarda: no borra, no reemplaza y no
entrega archivos. Las copias viajan sin cifrar por tu red, así que úsalo solo en una red de confianza.

## Qué se ha probado en una PS5 real

| Función | Estado |
|---|---|
| Bajar, editar y regresar la partida | Funciona |
| Dinero | Funciona |
| Atuendos de Lucia hechos en el editor 3D | Funciona |
| Agregar autos | Funciona con los cinco que se probaron: '90 Elegy, Windsor Drop, Schafter V12, 8F Drafter y Gauntlet Hellfire |
| Copias y comentarios a la computadora | Funciona |
| Looks listos, atuendos de Jason, peinados, armas, misiones y lo demás | Sin probar con esta app |

Los autos agregados se manejan, se guardan en su garaje y se pueden pintar y modificar en el juego. Pueden salir con un diseño o con el nombre
de un auto especial la primera vez.

## Qué cambia respecto a Save Garage

- El motor corre dentro del teléfono (Python con Chaquopy) y su página se muestra en un WebView.
- **Mi PS5:** una sola pantalla para preparar la consola, abrir, subir, restaurar y guardar copias.
- **Sin lo que aquí no se usa:** Xbox, VODKA, inicio de sesión en GarlicSaves, vincular y la Transferencia de datos de la PS5.
  Todas las secciones de edición siguen disponibles.
- **Copias a la computadora**, opcionales, por la red local.
- Aparte de la red local, solo se conecta al archivo público de claves (raw.githubusercontent.com). No usa GarlicSaves,
  savegarage.dev ni el aviso de versiones nuevas.
- **Looks listos:** en *Vestuario y equipo*, seis looks (tres de Jason y tres de Lucia) que se ponen con un botón en un espacio vacío, con su
  peinado. Se pueden ver en 3D y modificar antes de guardar. Aún sin probar en consola.
- **Buscar en el juego:** una lista temporal con las prendas de esos looks, dónde conseguirlas y espacio para comentarios. No lee ni
  cambia la partida.
- **Practicar sin consola:** abre una copia de la última partida que abriste en la app, con sus propios datos y sin red. La
  original no se toca y la copia no se puede subir a la consola. Si no hay ninguna, usa una inventada (`practica/SARC0001`).
- **Editor 3D con modelos del usuario:** la app los importa de un zip con `manifest.json`. Uno que solo trae
  autos se suma a los que ya hay.
- Editor de atuendos acomodado para el teléfono, con los nombres de las prendas en español.
- Nombre, logo e ícono propios; en español de inicio.

## Qué no incluye este repo

Ni el repo ni el APK incluyen modelos 3D del juego, claves ni partidas de nadie.

## Cómo está hecho

El código de Save Garage no está aquí: el workflow lo descarga en una versión fija (`SG_COMMIT`),
`herramientas/adaptar.py` le aplica los cambios y lo mete en el APK. Cada cambio en `main` compila un APK nuevo y
reemplaza el anterior en Releases.

| Archivo | Qué hace |
|---|---|
| `src/Taller.kt` | La app de Android |
| `python/taller.py` | Arranca el motor y limita a qué se puede conectar |
| `python/consola.py` | Baja, respalda, sube y comprueba las partidas |
| `python/laptop.py` | Manda las copias a la computadora |
| `laptop/recibir.py` | Las recibe en la computadora |
| `ui/mi-ps5.js` | La pantalla **Mi PS5** |
| `pruebas/` | Pruebas con una PS5 simulada: `prueba_consola.py`, `prueba_laptop.py` y `prueba_practica.py`. Además `prueba_modelos.py`: un zip solo de autos se suma sin tocar la ropa |

## Créditos

- **[Save Garage](https://github.com/NotHGM/save-garage), de NotHGM** (GPL v3 con términos adicionales): es la base de esta app. Quienes
  colaboraron en él y el trabajo de otros que incluye están en su
  [CREDITS.md](https://github.com/NotHGM/save-garage/blob/main/CREDITS.md) y en su NOTICE.
- **[PS5 Web File Manager](https://github.com/owendswang/ps5-web-file-manager), de owendswang:** baja y sube la partida. Corre en la
  consola; no va incluido aquí.
- **[GarlicTransfer](https://github.com/earthonion/GarlicTransfer), de earthonion:** su asistente descifra y cifra la partida en la
  consola. No va incluido aquí.
- **[SixNG](https://github.com/holdmysocks/SixNG), de holdmysocks** (GPL v3): con él se preparan los modelos 3D a partir de una copia
  propia del juego. Ni el programa ni los modelos van incluidos aquí.
- **[Chaquopy](https://chaquo.com/chaquopy/)** (Python dentro de Android) y **[cryptography](https://cryptography.io)**.
- **[Onest](https://fonts.google.com/specimen/Onest)**, la letra de la app (SIL Open Font License 1.1, en `licencias/`).
- **Guías consultadas para las tiendas y precios de Buscar en el juego:** [GTA Fits](https://gtafits.com), [GTA6Guides](https://gta6guides.cc),
  [How To Video Game](https://howtovideogame.com), [AllThings.How](https://allthings.how) y [Dexerto](https://www.dexerto.com/wikis/gta-6/).

Grand Theft Auto VI, sus nombres e imágenes son de Rockstar Games y Take-Two Interactive.

## Licencia

GNU GPL v3 ([LICENSE](LICENSE)) con los términos adicionales del archivo [NOTICE](NOTICE) de Save Garage, que también va incluido en la app.
Proyecto hecho por fans, sin relación con Rockstar Games ni Take-Two Interactive.
