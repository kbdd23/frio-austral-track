"""Optimiza las imágenes del frontend y las renombra en kebab-case.

Los originales se mueven a recursos/imagenes_fuente y se generan versiones
WebP livianas en frontend/public/img.
"""
from pathlib import Path
import shutil

from PIL import Image

RAIZ = Path(__file__).resolve().parent
ORIGEN = RAIZ / 'frontend' / 'public' / 'img'
DESTINO = RAIZ / 'frontend' / 'public' / 'img'
FUENTES = RAIZ / 'recursos' / 'imagenes_fuente'
FUENTES.mkdir(parents=True, exist_ok=True)

CONVERSIONES = {
    'LoginBannerCamionRefrigerado.png': ('camion-hero.webp', (1200, 675), 82),
    'MapaBaseCarreteraAustral.png': ('mapa-region.webp', (1200, 675), 82),
    'MontanasNevadasSidebarFooter.png': ('montanas.webp', (600, 450), 80),
    'SalmonPremium.jpeg': ('salmon.webp', (480, 360), 80),
    'Centolla.jpeg': ('centolla.webp', (480, 360), 80),
    'Mejillon.jpeg': ('mejillon.webp', (480, 360), 80),
    'PescadoFresco.jpeg': ('pescado.webp', (480, 360), 80),
    'IsotipoCopoNieveCamion.png': ('logo.webp', (256, 256), 85),
    'PagoSeguro.png': ('icono-pago.webp', (128, 128), 85),
    'IconCadenaFrioStock.png': ('icono-stock.webp', (128, 128), 85),
    'IconCertificadoFrio.png': ('icono-certificado.webp', (128, 128), 85),
}

for nombre_original, (nombre_final, tamano, calidad) in CONVERSIONES.items():
    ruta = ORIGEN / nombre_original
    if not ruta.exists():
        print(f'falta: {nombre_original}')
        continue

    imagen = Image.open(ruta)
    if imagen.mode not in ('RGB', 'RGBA'):
        imagen = imagen.convert('RGBA')
    imagen.thumbnail(tamano, Image.LANCZOS)
    salida = DESTINO / nombre_final
    imagen.save(salida, 'WEBP', quality=calidad, method=6)

    shutil.move(str(ruta), str(FUENTES / nombre_original))
    peso_kb = salida.stat().st_size / 1024
    print(f'{nombre_final:28} {imagen.size!s:14} {peso_kb:7.1f} KB')

print('\nOriginales en:', FUENTES)
print('Optimizadas en:', DESTINO)
