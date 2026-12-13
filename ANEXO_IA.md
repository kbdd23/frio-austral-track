# Anexo — Uso de inteligencia artificial

## 1. Propósito

Se utilizaron herramientas de IA generativa como apoyo en la codificación, la generación
de recursos visuales, la depuración y la validación del sistema, conforme al punto 10 de
las instrucciones de la evaluación y al criterio 9 de la rúbrica.

## 2. Herramientas y alcance

| Herramienta | Uso | Alcance |
|---|---|---|
| Asistente de código conversacional (Corex) | Generación y revisión de código | Modelos, serializers, vistas, permisos, componentes React y configuración de despliegue |
| Gemini Hydrogen | Generación de imágenes | Banner, logo, mapa base, fotografías de productos e iconos de servicios |
| Claude Code | Apoyo en el esquema de datos y avance del prototipo | Modelo relacional y scripts DDL del Anexo A |
| Documentación institucional (E2, E3 y reglas) | Contexto y restricciones | Requerimientos, arquitectura, reglas de negocio y criterios de evaluación |

## 3. Recomendaciones incorporadas

- Separación estricta entre frontend (React) y backend (DRF), comunicados por JSON.
- Autenticación JWT con `rest_framework_simplejwt` y expiración de tokens.
- Validación de las reglas de negocio RN-A01 a RN-A10 en el backend, no en el frontend.
- Credenciales y secretos fuera del código, mediante variables de entorno no versionadas.
- CORS restringido a los orígenes del frontend.
- Reutilización de la lógica térmica del prototipo de la Evaluación 3 (Módulo B).

## 4. Verificación realizada

| Verificación | Evidencia |
|---|---|
| Migraciones y datos de prueba | `makemigrations`, `migrate` y `seed_demo` ejecutados sin errores |
| Autenticación y roles | Login JWT correcto y respuestas 403 ante acciones no permitidas |
| Reglas de negocio | Rechazo de solapamiento (RN-A03) con código 400 |
| Módulo térmico | Alertas generadas a los 15 minutos exactos sobre −15 °C y −12 °C |
| Frontend | `npm run build` sin errores |
| Recursos visuales | Imágenes revisadas, recortadas y optimizadas antes de integrarlas |

## 5. Responsabilidad

Cada integrante revisó, comprendió y verificó el código y los recursos incorporados,
asumiendo la responsabilidad sobre su funcionamiento. La IA se utilizó como apoyo y no
como sustituto del criterio técnico del equipo.
