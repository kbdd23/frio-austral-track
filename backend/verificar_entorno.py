"""Verificación previa del entorno para iniciar Frío-Austral Track.

Códigos de salida:
    0   todo correcto
    10  versión de Python insuficiente
    11  dependencias faltantes
    20  MySQL no disponible o base inexistente
    21  credenciales o archivo .env inválidos
    30  Node.js ausente o versión insuficiente
    40  puerto ocupado
"""
import socket
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))


def leer_env():
    archivo = RAIZ / '.env'
    if not archivo.exists():
        return {}
    datos = {}
    for linea in archivo.read_text(encoding='utf-8').splitlines():
        linea = linea.strip()
        if not linea or linea.startswith('#') or '=' not in linea:
            continue
        clave, valor = linea.split('=', 1)
        datos[clave.strip()] = valor.strip()
    return datos


def verificar_python():
    if sys.version_info < (3, 10):
        return 10, f'Python {sys.version_info.major}.{sys.version_info.minor} es insuficiente (se requiere 3.10+)'
    return 0, f'Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}'


def verificar_dependencias():
    faltantes = []
    for modulo in ('django', 'rest_framework', 'pymysql', 'dotenv', 'corsheaders'):
        try:
            __import__(modulo)
        except ImportError:
            faltantes.append(modulo)
    if faltantes:
        return 11, 'Faltan dependencias: ' + ', '.join(faltantes)
    return 0, 'Dependencias del backend instaladas'


def verificar_mysql(env):
    if not env:
        return 21, 'No existe backend/.env (copie .env.example y configure MySQL)'
    try:
        import pymysql
    except ImportError:
        return 11, 'PyMySQL no está instalado'

    config = {
        'host': env.get('DB_HOST', '127.0.0.1'),
        'port': int(env.get('DB_PORT', '3306')),
        'user': env.get('DB_USER', 'frio'),
        'password': env.get('DB_PASSWORD', ''),
        'database': env.get('DB_NAME', 'frio_austral'),
        'connect_timeout': 5,
    }
    try:
        conexion = pymysql.connect(**config)
        conexion.close()
        return 0, f"MySQL accesible en {config['host']}:{config['port']} (base {config['database']})"
    except pymysql.err.OperationalError as error:
        codigo = error.args[0] if error.args else 0
        detalle = error.args[-1] if error.args else error
        if codigo in (1044, 1045):
            return 21, f"Credenciales rechazadas para '{config['user']}' en {config['host']}: {detalle}"
        if codigo == 1049:
            return 20, f"La base '{config['database']}' no existe. Créela o ajuste backend/.env"
        return 20, f'No se pudo conectar a MySQL: {detalle}'
    except Exception as error:
        return 20, f'Error de conexión con MySQL: {error}'


def verificar_node():
    try:
        salida = subprocess.run(['node', '--version'], capture_output=True, text=True, timeout=10)
    except FileNotFoundError:
        return 30, 'Node.js no está instalado o no está en el PATH'
    if salida.returncode != 0:
        return 30, 'Node.js no responde'
    version = salida.stdout.strip().lstrip('v')
    mayor = int(version.split('.')[0]) if version.split('.')[0].isdigit() else 0
    if mayor < 18:
        return 30, f'Node {version} es insuficiente (se requiere 18+)'
    return 0, f'Node {version}'


def puerto_libre(puerto):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as conexion:
        conexion.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            conexion.bind(('127.0.0.1', puerto))
            return True
        except OSError:
            return False


def verificar_puertos():
    ocupados = [str(puerto) for puerto in (8000, 5173) if not puerto_libre(puerto)]
    if ocupados:
        return 40, 'Puertos ocupados: ' + ', '.join(ocupados) + '. Cierre el proceso que los usa.'
    return 0, 'Puertos 8000 y 5173 libres'


def main():
    env = leer_env()
    chequeos = [
        ('Python', verificar_python()),
        ('Dependencias', verificar_dependencias()),
        ('MySQL', verificar_mysql(env)),
        ('Node', verificar_node()),
        ('Puertos', verificar_puertos()),
    ]

    codigo_final = 0
    for nombre, (codigo, mensaje) in chequeos:
        marca = 'OK   ' if codigo == 0 else 'FALLA'
        print(f'[{marca}] {nombre}: {mensaje}')
        if codigo != 0 and codigo_final == 0:
            codigo_final = codigo
    return codigo_final


if __name__ == '__main__':
    sys.exit(main())
