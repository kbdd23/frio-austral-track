# Frío-Austral Track — Evaluación Sumativa N°4

Sistema web para la gestión logística de Distribuidora Alimenticia Frío-Austral S.A.
Responde al **Anexo A (Gestión logística y operacional)** de Programación Backend e
incorpora el **Módulo B de evaluación térmica** exigido por Ingeniería de Software,
operando sobre una misma base de datos MySQL.

## Stack

| Componente | Tecnología |
|---|---|
| Backend | Django 5.2 + Django REST Framework |
| Base de datos | MySQL 8.0 |
| Autenticación | JWT (`djangorestframework-simplejwt`) |
| Frontend | React 18 + Vite + Axios |

## Estructura

```text
backend/
  config/         settings, urls, wsgi
  core/           Usuario con roles, JWT, permisos, comando seed_demo
  logistica/      Camion, Conductor, Ruta, Carga, Viaje y dashboard operacional
  termico/        LecturaTemperatura, AlertaTermica y evaluación de umbrales
frontend/
  src/            App.jsx, api.js, estilos
  public/img/     Recursos visuales optimizados (WebP)
iniciar.bat       Arranque automatizado en Windows
iniciar.sh        Arranque automatizado en Linux / macOS
recursos/         Imágenes fuente sin optimizar
```

## Requisitos previos

- Python 3.12 o superior
- Node.js 18 o superior (probado con 24)
- MySQL 8.0 con una base `frio_austral` y un usuario con permisos sobre ella

## Inicio rápido (automatizado)

El script verifica dependencias, crea el entorno virtual, instala paquetes, aplica
migraciones, carga datos de prueba y levanta ambos servicios.

- **Windows:** doble clic en `iniciar.bat`
- **Linux / macOS:** `chmod +x iniciar.sh && ./iniciar.sh`

## Instalación manual

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # ajustar credenciales de MySQL
python manage.py migrate
python manage.py seed_demo  # usuarios y datos de demostración
python manage.py runserver
```

La API queda disponible en `http://127.0.0.1:8000/api/`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

La interfaz queda disponible en `http://localhost:5173`.

## Usuarios de prueba

| Usuario | Contraseña | Rol |
|---|---|---|
| `admin` | `Admin12345` | Administrador |
| `operaciones` | `Ops12345` | Encargado de operaciones |
| `conductor` | `Conductor123` | Conductor |

## Pruebas automatizadas

El backend incluye 34 pruebas que cubren autenticación, reglas de negocio, evaluación
térmica y criterios de seguridad.

| Suite | Archivo | Pruebas | Qué verifica |
|---|---|---|---|
| Autenticación | `core/tests.py` | 3 | Login JWT, acceso sin token (401) y permisos por rol (403) |
| Reglas de negocio | `logistica/tests.py` | 8 | RN-A01 a RN-A10: patente única, camión no asignable, solapamiento, capacidad, transiciones de estado, inmutabilidad y acceso del conductor |
| Evaluación térmica | `termico/tests.py` | 8 | Rango normal, desviación, 15 minutos exactos, alerta, ruptura, duplicados y cierre de alertas |
| Seguridad y transacciones | `logistica/test_seguridad.py` | 9 | Viaje rechazado sin rastro, capacidad por el endpoint de cargas, cargas de viajes finalizados y ruta del día |
| Seguridad térmica | `termico/test_seguridad.py` | 6 | Conductor sin permiso para alterar lecturas y resumen acotado a su ruta |

### Ejecución con MySQL

```bash
cd backend
.venv/bin/python manage.py test
```

Django crea y destruye una base `test_frio_austral`; el usuario de MySQL debe tener
permisos para crearla.

### Ejecución rápida con SQLite

```bash
cd backend
.venv/bin/python manage.py test --settings=config.settings_test
```

`config/settings_test.py` usa SQLite en memoria y un hasher liviano, sin tocar MySQL.

### Resultado esperado

```text
Ran 34 tests in ~51s
OK
```

## Endpoints principales

| Método | Ruta | Descripción |
|---|---|---|
| POST | `/api/auth/login/` | Obtener access y refresh JWT |
| POST | `/api/auth/token/refresh/` | Renovar el access token |
| CRUD | `/api/camiones/` | Camiones (RF-A01) |
| CRUD | `/api/conductores/` | Conductores (RF-A02) |
| CRUD | `/api/rutas/` | Rutas (RF-A03) |
| CRUD | `/api/cargas/` | Cargas (RF-A04) |
| CRUD | `/api/viajes/` | Viajes, asignación y seguimiento (RF-A05 a RF-A07) |
| GET | `/api/dashboard/` | Indicadores operacionales y térmicos (RF-A08) |
| CRUD | `/api/lecturas/` | Lecturas térmicas con evaluación automática |
| GET/PATCH | `/api/alertas/` | Alertas térmicas y resolución |
| GET | `/api/termico/resumen/` | Promedio, total de lecturas y alertas activas |

## Reglas de negocio implementadas

RN-A01 a RN-A10 se validan en el backend: identificación única de vehículos, vehículos
fuera de servicio no asignables, no solapamiento de conductor y camión, capacidad máxima
de carga, secuencia de estados del viaje, inmutabilidad de viajes finalizados, acceso del
conductor solo a sus viajes e indicadores calculados desde la base de datos.

## Módulo térmico (Ingeniería de Software)

Réplica de la lógica del prototipo de la Evaluación 3: rango normal entre −22 °C y −18 °C,
alerta crítica cuando la temperatura supera −15 °C durante más de 15 minutos y ruptura de
cadena cuando supera −12 °C durante más de 15 minutos, sin duplicar alertas activas.
