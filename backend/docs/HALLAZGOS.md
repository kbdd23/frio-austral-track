# Hallazgos y refactorización

Evidencia para la Actividad 5. Cada hallazgo incluye el código original, la corrección,
la prueba que lo demuestra y su relación con ISO/IEC 25000 e ISO/IEC 27001.

## Hallazgo 1: activación incorrecta a los 15 minutos exactos

**Síntoma.** El sistema generaba la alerta crítica cuando la anomalía cumplía exactamente
15 minutos, aunque la regla exige una persistencia *superior* a 15 minutos.

**Código original** (`backend/termico/services.py`):

```python
if inicio and (lectura.fecha_hora - inicio) >= timedelta(minutes=MINUTOS_PERSISTENCIA):
```

**Código corregido:**

```python
if inicio and (lectura.fecha_hora - inicio) > timedelta(minutes=MINUTOS_PERSISTENCIA):
```

**Pruebas:** `termico.tests.EvaluacionTermicaTests.test_quince_minutos_exactos_no_activan`
y `test_quince_minutos_y_un_segundo_activan`.

**Justificación.** ISO/IEC 25000 (SQuaRE), adecuación funcional: la implementación se
alinea con la regla de negocio RN-B05. ISO/IEC 27001, A.8.16 (monitorización): una alerta
prematura degrada la confiabilidad del monitoreo y genera falsos positivos.

## Hallazgo 2: alertas que no se cierran al recuperar el rango normal

**Síntoma.** Cuando la temperatura volvía al rango normal, la alerta permanecía activa.
Una segunda anomalía posterior se interpretaba como duplicada y no generaba alerta nueva.

**Código original.** `evaluar_lectura` solo creaba o actualizaba alertas; no cerraba las
existentes al normalizarse la temperatura.

**Código corregido:**

```python
if RANGO_MIN <= temperatura <= RANGO_MAX:
    AlertaTermica.objects.filter(
        viaje=lectura.viaje, estado=AlertaTermica.Estado.ACTIVA
    ).update(estado=AlertaTermica.Estado.RESUELTA, fecha_resolucion=lectura.fecha_hora)
```

**Pruebas:** `termico.tests.EvaluacionTermicaTests.test_alerta_se_cierra_al_normalizar`
y `test_nueva_anomalia_genera_nueva_alerta`.

**Justificación.** ISO/IEC 25000, fiabilidad: el estado del sistema refleja la condición
real de la carga. ISO/IEC 27001, A.5.24 (gestión de incidentes): permite distinguir un
incidente cerrado de uno activo y registrar su resolución.

## Cómo ejecutar las pruebas

```bash
cd backend
.venv/bin/python manage.py test -v 2
```
