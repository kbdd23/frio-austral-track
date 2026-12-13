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

## Hallazgo 3: un viaje rechazado quedaba guardado

**Síntoma.** La API respondía 400 (camión en mantención, exceso de peso o conductor
ocupado), pero el viaje y sus cargas quedaban escritos en la base. Una edición rechazada
también persistía.

**Código original** (`backend/logistica/serializers.py`):

```python
def create(self, validated_data):
    cargas = validated_data.pop('carga_ids', [])
    viaje = Viaje(**validated_data)
    viaje.save()
    self._aplicar_cargas(viaje, cargas)
    self._validar_reglas(viaje)   # falla después de haber guardado
```

**Código corregido** (igual en `update`):

```python
@transaction.atomic
def create(self, validated_data):
```

**Pruebas** (`logistica.test_seguridad.ViajesRechazadosTests`): `test_camion_en_mantencion`,
`test_exceso_de_peso`, `test_conductor_ocupado`, `test_edicion_rechazada_conserva_el_viaje`.

**Justificación.** ISO/IEC 25000, fiabilidad (tolerancia a fallos): una operación rechazada
no deja datos a medias. ISO/IEC 27001, A.8.28 (codificación segura): protege la integridad
de los registros.

## Hallazgo 4: las reglas de carga se evitaban por `/api/cargas/`

**Síntoma.** Asignando cargas desde su propio endpoint se superaba la capacidad del camión,
y se podían mover o borrar cargas de viajes finalizados.

**Código original** (`backend/logistica/serializers.py`):

```python
class CargaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Carga
        fields = '__all__'
```

**Código corregido** (extracto; `CargaViewSet.perform_destroy` protege el borrado):

```python
def validate(self, attrs):
    actual = self.instance.viaje if self.instance else None
    nuevo = attrs.get('viaje', actual)
    if actual and actual.estado == Viaje.Estado.FINALIZADO:
        raise serializers.ValidationError('La carga pertenece a un viaje finalizado (RN-A07).')
    ...
    if total > nuevo.camion.capacidad_carga_kg:
        raise serializers.ValidationError(...)
```

**Pruebas:** `test_capacidad_tambien_por_el_endpoint_de_cargas` y
`test_carga_de_viaje_finalizado_es_inmutable`.

**Justificación.** ISO/IEC 25000, adecuación funcional: RN-A04 y RN-A07 se cumplen por
cualquier vía. ISO/IEC 27001, A.5.33 (protección de registros).

## Hallazgo 5: el conductor accedía más allá de su ruta del día (OWASP A01)

**Síntoma.** Un conductor editaba o borraba sus lecturas térmicas, veía rutas, cargas,
camiones y alertas ajenas, y abría el panel general.

**Código original** (`termico/views.py` y `logistica/views.py`):

```python
class AlertaTermicaViewSet(viewsets.ModelViewSet):
    def get_queryset(self):
        queryset = AlertaTermica.objects.select_related('viaje', 'viaje__camion')

class DashboardView(APIView):
    permission_classes = [EsAdministradorUOperaciones]   # permite GET a cualquiera
```

**Código corregido:**

```python
if self.request.user.rol == 'CONDUCTOR':
    queryset = queryset.filter(viaje__in=viajes_del_conductor(self.request.user))

class DashboardView(APIView):
    permission_classes = [EsGerencia]
```

`viajes_del_conductor` (`logistica/services.py`) devuelve los viajes programados para hoy y
el que esté en curso. Las lecturas quedan de solo consulta y registro para el conductor, y
la web lo envía a "Mis Viajes".

**Pruebas:** `logistica.test_seguridad.RutaDelDiaTests` y
`termico.test_seguridad.AccesoConductorTests`.

**Justificación.** ISO/IEC 25000, seguridad (confidencialidad e integridad). ISO/IEC 27001,
A.5.15 (control de acceso) y A.8.3 (restricción de acceso a la información).

## Resultados antes y después

Mismas 34 pruebas (19 previas y 15 complementarias), SQLite en memoria, versiones de
`requirements.txt`.

| Código | Aprobadas | Fallidas | Registro |
|---|---|---|---|
| `beta` (`2dbb906`) con las pruebas nuevas | 23 | 11 | [antes](evidencias/antes_beta_2dbb906.txt) |
| Con las correcciones de los hallazgos 3 a 5 | 34 | 0 | [después](evidencias/despues_correcciones.txt) |

Los hallazgos 1 y 2 ya estaban corregidos en `2dbb906`. No se probó contra MySQL ni se
compiló el frontend.

## Cómo ejecutar las pruebas

Con MySQL configurado:

```bash
cd backend
.venv/bin/python manage.py test -v 2
```

Sin MySQL, en SQLite en memoria:

```bash
cd backend
.venv/bin/python manage.py test -v 2 --settings=config.settings_test
```
