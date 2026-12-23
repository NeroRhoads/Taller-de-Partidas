"""Vuelve a dibujar la portada del menú (res/drawable-nodpi/portada.webp) con la ilustración original de guia/index.html.
Uso en la laptop: portada.py <carpeta temporal> <ui/fonts de Save Garage>   (necesita Edge y Pillow; el repo ya trae la imagen hecha)"""
import pathlib
import re
import subprocess
import sys
from PIL import Image
AQUI, T = pathlib.Path(__file__).resolve().parent.parent, pathlib.Path(sys.argv[1]).resolve()
svg = re.search(r'<header>\s*(<svg.*?</svg>)', (AQUI / 'guia/index.html').read_text('utf-8'), re.S)[1].replace('#21103a', '#100f27')      # el fondo de la app
LETRAS = pathlib.Path(sys.argv[2]).resolve().as_uri()
(T / 'portada.html').write_text('''<!DOCTYPE html><meta charset="utf-8">
<style>@font-face{font-family:T;src:url(''' + LETRAS + '''/archivo-display.woff2);font-weight:500 900;font-stretch:62% 100%}@font-face{font-family:O;src:url(''' + LETRAS + '''/onest-text.woff2);font-weight:400 700}
body{margin:0;width:400px;height:350px;overflow:hidden;position:relative;background:#100f27}svg{display:block;width:400px;height:350px}
div{position:absolute;inset:0 0 auto;padding-top:26px;text-align:center;color:#2a0d3f}h1{margin:0;font:800 46px/1.02 T;font-stretch:75%}p{margin:8px 0 0;font:600 15.5px/1.3 O}</style>
''' + svg + '<div><h1>Taller de Partidas</h1><p>Partidas del modo historia de GTA VI en PS5</p></div>', 'utf-8')
subprocess.run(['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', '--headless=new', f'--user-data-dir={T / "edge"}', '--hide-scrollbars', '--force-color-profile=srgb',
                '--window-size=400,350', '--force-device-scale-factor=3.2', '--virtual-time-budget=8000', f'--screenshot={T / "portada.png"}', (T / 'portada.html').as_uri()], check=True)
im = Image.open(T / 'portada.png').convert('RGB').crop((0, 0, 1280, 1120))
sal = AQUI / 'res/drawable-nodpi/portada.webp'; sal.parent.mkdir(exist_ok=True)
im.save(sal, quality=88, method=6)
print(im.size, sal.stat().st_size, im.getpixel((640, 1118)), im.getpixel((5, 1118)))
