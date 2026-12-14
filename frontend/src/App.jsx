import { useEffect, useState } from 'react'
import { BrowserRouter, Routes, Route, Navigate, NavLink } from 'react-router-dom'
import api from './api'
import './App.css'

const SEDES = ['Puerto Montt', 'Castro', 'Punta Arenas']
const ESTADOS_CAMION = ['Disponible', 'En Ruta', 'Mantencion', 'Fuera de Servicio']
const ESTADOS_VIAJE = ['Programado', 'En Curso', 'Finalizado', 'Cancelado']

const RECURSOS = [
  { nombre: 'camiones', etiqueta: 'Camiones', titulo: 'Gestión de camiones', subtitulo: 'RF-A01 · Identificación, capacidad, sede y disponibilidad', icono: 'camion', singular: 'camión', descripcion: 'Vehículo refrigerado de la flota: patente, capacidad y sede.', campos: [
    { nombre: 'patente' }, { nombre: 'caracteristicas', tipo: 'lista' },
    { nombre: 'capacidad_carga_kg', tipo: 'numero' },
    { nombre: 'sede', tipo: 'lista', opciones: SEDES },
    { nombre: 'estado', tipo: 'lista', opciones: ESTADOS_CAMION },
  ]},
  { nombre: 'conductores', etiqueta: 'Conductores', titulo: 'Gestión de conductores', subtitulo: 'RF-A02 · Licencia, sede y disponibilidad operacional', icono: 'usuario', singular: 'conductor', descripcion: 'Persona habilitada para operar un camión, con licencia y disponibilidad.', campos: [
    { nombre: 'usuario', tipo: 'relacion', recurso: 'usuarios' },
    { nombre: 'licencia' },
    { nombre: 'sede', tipo: 'lista', opciones: SEDES },
    { nombre: 'disponibilidad', tipo: 'booleano' },
  ]},
  { nombre: 'rutas', etiqueta: 'Rutas', titulo: 'Rutas de transporte', subtitulo: 'RF-A03 · Origen, destino, distancia y duración', icono: 'ruta', singular: 'ruta', descripcion: 'Trayecto entre origen y destino, con distancia y duración estimada.', campos: [
    { nombre: 'origen', tipo: 'lista' }, { nombre: 'destino', tipo: 'lista' },
    { nombre: 'distancia_km', tipo: 'numero' }, { nombre: 'duracion_min', tipo: 'numero' },
  ]},
  { nombre: 'cargas', etiqueta: 'Cargas', titulo: 'Gestión de cargas', subtitulo: 'RF-A04 · Producto, peso, cliente y conservación', icono: 'caja', singular: 'carga', descripcion: 'Producto que viaja en un camión: tipo, cantidad, peso, cliente y condiciones de frío.', campos: [
    { nombre: 'tipo_producto', tipo: 'lista' }, { nombre: 'cantidad', tipo: 'numero' },
    { nombre: 'peso_kg', tipo: 'numero' },
    { nombre: 'cliente_destinatario', tipo: 'lista' },
    { nombre: 'condiciones_conservacion', tipo: 'lista' },
    { nombre: 'viaje', tipo: 'relacion', recurso: 'viajes' },
  ]},
  { nombre: 'viajes', etiqueta: 'Viajes', titulo: 'Programación de viajes', subtitulo: 'RF-A05 a RF-A07 · Asignación, seguimiento e historial', icono: 'mapa', singular: 'viaje', descripcion: 'Asignación de camión, conductor, ruta y cargas para una fecha.', campos: [
    { nombre: 'camion', tipo: 'relacion', recurso: 'camiones' },
    { nombre: 'conductor', tipo: 'relacion', recurso: 'conductores' },
    { nombre: 'ruta', tipo: 'relacion', recurso: 'rutas' },
    { nombre: 'estado', tipo: 'lista', opciones: ESTADOS_VIAJE },
    { nombre: 'fecha_programada', tipo: 'fecha' },
  ]},
]

const ESTADOS = {
  Disponible: 'verde', 'En Ruta': 'azul', Mantencion: 'ambar', 'Fuera de Servicio': 'rojo',
  Programado: 'azul', 'En Curso': 'ambar', Finalizado: 'verde', Cancelado: 'rojo',
  Normal: 'verde', Desviacion: 'ambar', Alerta: 'rojo', Ruptura: 'rojo',
}

const ESTADOS_ALERTA = { Alerta: 'ambar', Ruptura: 'rojo' }

const ETIQUETAS = {
  patente: 'Patente', caracteristicas: 'Características', capacidad_carga_kg: 'Capacidad (kg)',
  sede: 'Sede', estado: 'Estado', usuario: 'Usuario', licencia: 'Licencia',
  disponibilidad: 'Disponible', origen: 'Origen', destino: 'Destino',
  distancia_km: 'Distancia (km)', duracion_min: 'Duración (min)',
  tipo_producto: 'Producto', cantidad: 'Cantidad', peso_kg: 'Peso (kg)',
  cliente_destinatario: 'Cliente', condiciones_conservacion: 'Conservación',
  viaje: 'Viaje', camion: 'Camión', conductor: 'Conductor', ruta: 'Ruta',
  fecha_programada: 'Fecha programada',
}

const IMAGENES_PRODUCTO = {
  salmon: '/img/salmon.webp',
  centolla: '/img/centolla.webp',
  mejillon: '/img/mejillon.webp',
  pescado: '/img/pescado.webp',
}

function normalizar(texto = '') {
  return String(texto).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '')
}

function imagenProducto(tipo = '') {
  const clave = normalizar(tipo)
  const encontrada = Object.keys(IMAGENES_PRODUCTO).find((nombre) => clave.includes(nombre))
  return encontrada ? IMAGENES_PRODUCTO[encontrada] : IMAGENES_PRODUCTO.pescado
}

const ICONOS = {
  panel: 'M4 4h7v7H4zM13 4h7v4h-7zM13 11h7v9h-7zM4 14h7v6H4z',
  camion: 'M3 7h10v8H3zM13 10h4l3 3v2h-7zM6 19a1.6 1.6 0 100-3.2 1.6 1.6 0 000 3.2zM17 19a1.6 1.6 0 100-3.2 1.6 1.6 0 000 3.2z',
  usuario: 'M12 11.5a3.6 3.6 0 100-7.2 3.6 3.6 0 000 7.2zM4.5 20a7.5 7.5 0 0115 0',
  ruta: 'M4 19h5M15 19h5M6 19c0-4 4-3 6-6s-1-6 5-6',
  caja: 'M3.5 8L12 3.5 20.5 8v8L12 20.5 3.5 16zM3.5 8L12 12.5 20.5 8M12 12.5v8',
  mapa: 'M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2zM9 4v14M15 6v14',
  salir: 'M15 8l4 4-4 4M19 12H9M11 4H5v16h6',
  frio: 'M12 2v20M4 7l16 10M20 7L4 17',
}

function Icono({ nombre, tamano = 18 }) {
  return (
    <svg width={tamano} height={tamano} viewBox="0 0 24 24" fill="none"
      stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round">
      <path d={ICONOS[nombre] || ICONOS.panel} />
    </svg>
  )
}

function usuarioActual() {
  try { return JSON.parse(localStorage.getItem('usuario') || 'null') } catch { return null }
}

function Placeholder({ clase = '', texto = 'placeholder' }) {
  return <div className={`placeholder ${clase}`}>{texto}</div>
}

function Login() {
  const [credenciales, setCredenciales] = useState({ username: '', password: '' })
  const [error, setError] = useState('')

  async function enviar(e) {
    e.preventDefault()
    setError('')
    try {
      const { data } = await api.post('/auth/login/', credenciales)
      localStorage.setItem('access', data.access)
      localStorage.setItem('refresh', data.refresh)
      localStorage.setItem('usuario', JSON.stringify(data.usuario))
      window.location.href = '/'
    } catch (err) {
      setError(err.response?.data?.detail || 'Credenciales inválidas')
    }
  }

  return (
    <div className="login">
      <form onSubmit={enviar}>
        <div className="logo"><img className="logo-imagen" src="/img/logo.webp" alt="" /> Frío-Austral <span>Track</span></div>
        <p className="sub">Plataforma de gestión logística</p>
        <input placeholder="Usuario" value={credenciales.username}
          onChange={(e) => setCredenciales({ ...credenciales, username: e.target.value })} />
        <input type="password" placeholder="Contraseña" value={credenciales.password}
          onChange={(e) => setCredenciales({ ...credenciales, password: e.target.value })} />
        <button type="submit">Ingresar</button>
        {error && <p className="error">{error}</p>}
      </form>
    </div>
  )
}

function Layout({ children, titulo, subtitulo }) {
  const usuario = usuarioActual()
  const esConductor = usuario?.rol === 'CONDUCTOR'
  const enlaces = esConductor
    ? [{ nombre: 'viajes', etiqueta: 'Mis Viajes', icono: 'mapa' }]
    : [{ nombre: 'dashboard', etiqueta: 'Panel Principal', icono: 'panel' },
       { nombre: 'temperaturas', etiqueta: 'Monitoreo térmico', icono: 'frio' },
       ...RECURSOS.map((r) => ({ nombre: r.nombre, etiqueta: r.etiqueta, icono: r.icono }))]
  const iniciales = (usuario?.nombre || usuario?.username || '?').slice(0, 2).toUpperCase()

  function salir() {
    localStorage.removeItem('access')
    localStorage.removeItem('refresh')
    localStorage.removeItem('usuario')
    window.location.href = '/login'
  }

  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="logo">
          <img className="logo-imagen" src="/img/logo.webp" alt="" />
          <div>Frío-Austral<small>TRACK</small></div>
        </div>
        {enlaces.map((e) => (
          <NavLink key={e.nombre} to={`/${e.nombre}`} className={({ isActive }) => (isActive ? 'active' : '')}>
            <Icono nombre={e.icono} /> {e.etiqueta}
          </NavLink>
        ))}
        <img className="sidebar-imagen" src="/img/montanas.webp" alt="" />
        <div className="pie">
          <div className="nombre">{usuario?.nombre || usuario?.username}</div>
          <div className="rol">{usuario?.rol}</div>
          <button onClick={salir}><Icono nombre="salir" tamano={14} /> Cerrar sesión</button>
        </div>
      </aside>
      <div className="contenido">
        <header className="topbar">
          <div>
            <h1>{titulo}</h1>
            <p>{subtitulo}</p>
          </div>
          <div className="avatar">{iniciales}</div>
        </header>
        <main>{children}</main>
      </div>
    </div>
  )
}

const SEDE_POSICION = {
  'Puerto Montt': { x: 38, y: 46 },
  Castro: { x: 27, y: 63 },
  'Punta Arenas': { x: 58, y: 24 },
}

const DESTINO_POSICION = {
  'Hotel del Sur': { x: 50, y: 38 },
  Santiago: { x: 62, y: 22 },
  'Supermercados Sur': { x: 45, y: 60 },
  Castro: { x: 27, y: 63 },
  'Puerto Montt': { x: 38, y: 46 },
  'Punta Arenas': { x: 58, y: 24 },
}

function posicionDestino(nombre) {
  return DESTINO_POSICION[nombre] || { x: 55, y: 35 }
}

function MapaFlota({ camiones, lecturas, viajes = [], seleccionadoId, onSeleccionar }) {
  const [desplazamiento, setDesplazamiento] = useState(0)
  const [zoom, setZoom] = useState(1)

  useEffect(() => {
    const intervalo = setInterval(() => setDesplazamiento((valor) => valor + 0.15), 1500)
    return () => clearInterval(intervalo)
  }, [])

  const porSede = {}
  camiones.forEach((camion) => {
    if (!porSede[camion.sede]) porSede[camion.sede] = []
    porSede[camion.sede].push(camion)
  })

  const posiciones = {}
  Object.entries(porSede).forEach(([sede, lista]) => {
    const base = SEDE_POSICION[sede] || { x: 40, y: 50 }
    lista.forEach((camion, indice) => {
      const angulo = indice * 2.39996
      const radio = lista.length > 1 ? 1.2 + Math.sqrt(indice) * 1.35 : 0
      posiciones[camion.id] = {
        x: base.x + Math.cos(angulo) * radio,
        y: base.y + Math.sin(angulo) * radio * 0.65,
      }
    })
  })

  function cambiarZoom(delta) {
    setZoom((valor) => Math.min(3, Math.max(1, Number((valor + delta).toFixed(1)))))
  }

  const viajesActivos = (viajes || []).filter((viaje) => ['Programado', 'En Curso'].includes(viaje.estado))

  return (
    <div className="mapa-flota">
      <div className="mapa-escena" style={{ transform: `scale(${zoom})` }}>
        <img className="mapa-fondo" src="/img/mapa-region.webp" alt="Mapa de la Región de Los Lagos y Aysén" />
        <svg className="mapa-rutas" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
          {viajesActivos.map((viaje) => {
            const camion = (camiones || []).find((item) => item.patente === viaje.camion_nombre)
            if (!camion) return null
            const origen = posiciones[camion.id] || SEDE_POSICION[camion.sede] || { x: 40, y: 50 }
            const destino = posicionDestino(viaje.ruta_nombre)
            const activa = seleccionadoId === camion.id
            return (
              <g key={viaje.id}>
                <line x1={origen.x} y1={origen.y} x2={destino.x} y2={destino.y}
                  className={`ruta ${activa ? 'activa' : ''}`} />
                <circle cx={destino.x} cy={destino.y} r={activa ? 1.4 : 0.9}
                  className={`destino ${activa ? 'activa' : ''}`} />
              </g>
            )
          })}
        </svg>
        {camiones.map((camion) => {
          const base = posiciones[camion.id] || { x: 40, y: 50 }
          const enRuta = camion.estado === 'En Ruta'
          const amplitud = enRuta ? 1.6 : 0.5
          const x = base.x + Math.sin(desplazamiento + camion.id) * amplitud
          const y = base.y + Math.cos(desplazamiento * 0.8 + camion.id) * amplitud * 0.6
          const ultima = lecturas.find((lectura) => lectura.camion_patente === camion.patente)
          return (
            <button key={camion.id} type="button"
              className={`pin-camion ${enRuta ? 'en-ruta' : ''}`}
              style={{ left: `${x}%`, top: `${y}%` }}
              onClick={() => onSeleccionar(camion)}
              title={`${camion.patente} · ${camion.estado}`}>
              <span className="pin-icono"><Icono nombre="camion" tamano={14} /></span>
              <span className="pin-etiqueta">{camion.patente}</span>
              {ultima && <span className="pin-temperatura">{Math.round(Number(ultima.temperatura))}°</span>}
            </button>
          )
        })}
      </div>
      <div className="mapa-controles">
        <button type="button" onClick={() => cambiarZoom(0.5)} title="Acercar">+</button>
        <button type="button" onClick={() => cambiarZoom(-0.5)} title="Alejar">-</button>
      </div>
      <div className="mapa-leyenda">
        <span><i className="punto verde" /> Disponible</span>
        <span><i className="punto azul" /> En ruta</span>
        <span><i className="punto ambar" /> Mantención</span>
      </div>
    </div>
  )
}

function DrawerCamion({ camion, lecturas, viajes, onCerrar }) {
  const viajesCamion = viajes.filter((viaje) => viaje.camion === camion.id || viaje.camion_nombre === camion.patente)
  const lecturasCamion = lecturas.filter((lectura) => lectura.camion_patente === camion.patente)
  const ultima = lecturasCamion[0]
  const promedio = lecturasCamion.length
    ? lecturasCamion.reduce((suma, lectura) => suma + Number(lectura.temperatura), 0) / lecturasCamion.length
    : null

  return (
    <div className="drawer-fondo" onClick={onCerrar}>
      <aside className="drawer" onClick={(evento) => evento.stopPropagation()}>
        <header>
          <div>
            <h3>{camion.patente}</h3>
            <span className={`badge ${ESTADOS[camion.estado] || 'gris'}`}>{camion.estado}</span>
          </div>
          <button className="cerrar" onClick={onCerrar} type="button">×</button>
        </header>
        <dl>
          <dt>Sede</dt><dd>{camion.sede}</dd>
          <dt>Capacidad</dt><dd>{camion.capacidad_carga_kg} kg</dd>
          <dt>Características</dt><dd>{camion.caracteristicas}</dd>
          <dt>Temperatura actual</dt><dd>{ultima ? `${Number(ultima.temperatura).toFixed(1)} °C` : 'Sin lecturas'}</dd>
          <dt>Promedio térmico</dt><dd>{promedio != null ? `${promedio.toFixed(1)} °C` : '—'}</dd>
        </dl>
        <h4>Viajes asignados</h4>
        <table>
          <thead><tr><th>#</th><th>Ruta</th><th>Estado</th><th>Peso</th></tr></thead>
          <tbody>
            {viajesCamion.map((viaje) => (
              <tr key={viaje.id}>
                <td>{viaje.id}</td>
                <td>{viaje.ruta_nombre}</td>
                <td><span className={`badge ${ESTADOS[viaje.estado] || 'gris'}`}>{viaje.estado}</span></td>
                <td>{viaje.peso_total} kg</td>
              </tr>
            ))}
            {viajesCamion.length === 0 && <tr><td colSpan={4}>Sin viajes</td></tr>}
          </tbody>
        </table>
        {ultima && <p className="ayuda">Última lectura: {new Date(ultima.fecha_hora).toLocaleString('es-CL')}</p>}
      </aside>
    </div>
  )
}

function DrawerKpi({ tipo, camiones, viajes, lecturas, alertas, onCerrar }) {
  const titulos = {
    camiones: 'Camiones en flota',
    disponibles: 'Camiones disponibles',
    programados: 'Viajes programados',
    enCurso: 'Viajes en curso y cerrados',
    temperatura: 'Resumen térmico',
    alertas: 'Alertas térmicas activas',
  }

  let contenido = null
  if (tipo === 'camiones' || tipo === 'disponibles') {
    const lista = tipo === 'disponibles' ? camiones.filter((camion) => camion.estado === 'Disponible') : camiones
    contenido = (
      <table>
        <thead><tr><th>Patente</th><th>Sede</th><th>Estado</th><th>Capacidad</th></tr></thead>
        <tbody>
          {lista.map((camion) => (
            <tr key={camion.id}>
              <td>{camion.patente}</td>
              <td>{camion.sede}</td>
              <td><span className={`badge ${ESTADOS[camion.estado] || 'gris'}`}>{camion.estado}</span></td>
              <td>{camion.capacidad_carga_kg} kg</td>
            </tr>
          ))}
          {lista.length === 0 && <tr><td colSpan={4}>Sin camiones</td></tr>}
        </tbody>
      </table>
    )
  } else if (tipo === 'programados' || tipo === 'enCurso') {
    const lista = viajes.filter((viaje) => (
      tipo === 'programados' ? viaje.estado === 'Programado' : ['En Curso', 'Finalizado'].includes(viaje.estado)
    ))
    contenido = (
      <table>
        <thead><tr><th>#</th><th>Camión</th><th>Ruta</th><th>Estado</th><th>Peso</th></tr></thead>
        <tbody>
          {lista.map((viaje) => (
            <tr key={viaje.id}>
              <td>{viaje.id}</td>
              <td>{viaje.camion_nombre}</td>
              <td>{viaje.ruta_nombre}</td>
              <td><span className={`badge ${ESTADOS[viaje.estado] || 'gris'}`}>{viaje.estado}</span></td>
              <td>{viaje.peso_total} kg</td>
            </tr>
          ))}
          {lista.length === 0 && <tr><td colSpan={5}>Sin viajes</td></tr>}
        </tbody>
      </table>
    )
  } else if (tipo === 'alertas') {
    const activas = alertas.filter((alerta) => alerta.estado === 'Activa')
    contenido = (
      <table>
        <thead><tr><th>Tipo</th><th>Camión</th><th>Máx.</th><th>Inicio</th></tr></thead>
        <tbody>
          {activas.map((alerta) => (
            <tr key={alerta.id}>
              <td><span className={`badge ${ESTADOS_ALERTA[alerta.tipo] || 'rojo'}`}>{alerta.tipo}</span></td>
              <td>{alerta.camion_patente}</td>
              <td>{Number(alerta.temperatura_maxima).toFixed(1)} °C</td>
              <td>{new Date(alerta.fecha_inicio).toLocaleString('es-CL')}</td>
            </tr>
          ))}
          {activas.length === 0 && <tr><td colSpan={4}>Sin alertas activas</td></tr>}
        </tbody>
      </table>
    )
  } else if (tipo === 'temperatura') {
    const porViaje = {}
    lecturas.forEach((lectura) => {
      if (!porViaje[lectura.viaje]) {
        porViaje[lectura.viaje] = { viaje: lectura.viaje, camion: lectura.camion_patente, total: 0, suma: 0 }
      }
      porViaje[lectura.viaje].total += 1
      porViaje[lectura.viaje].suma += Number(lectura.temperatura)
    })
    const lista = Object.values(porViaje)
    contenido = (
      <>
        <p className="ayuda">Total de lecturas: {lecturas.length}</p>
        <table>
          <thead><tr><th>Viaje</th><th>Camión</th><th>Lecturas</th><th>Promedio</th></tr></thead>
          <tbody>
            {lista.map((fila) => (
              <tr key={fila.viaje}>
                <td>{fila.viaje}</td>
                <td>{fila.camion}</td>
                <td>{fila.total}</td>
                <td>{Number(fila.suma / fila.total).toFixed(1)} °C</td>
              </tr>
            ))}
            {lista.length === 0 && <tr><td colSpan={4}>Sin lecturas</td></tr>}
          </tbody>
        </table>
      </>
    )
  }

  return (
    <div className="drawer-fondo" onClick={onCerrar}>
      <aside className="drawer" onClick={(evento) => evento.stopPropagation()}>
        <header>
          <h3>{titulos[tipo]}</h3>
          <button className="cerrar" onClick={onCerrar} type="button">×</button>
        </header>
        {contenido}
      </aside>
    </div>
  )
}

function Dashboard() {
  const [datos, setDatos] = useState(null)
  const [viajes, setViajes] = useState([])
  const [camiones, setCamiones] = useState([])
  const [lecturas, setLecturas] = useState([])
  const [rutas, setRutas] = useState([])
  const [alertas, setAlertas] = useState([])
  const [drawerKpi, setDrawerKpi] = useState(null)
  const [seleccionado, setSeleccionado] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api.get('/dashboard/').then((r) => setDatos(r.data))
      .catch((e) => setError(String(e.response?.data?.detail || e)))
    api.get('/viajes/').then((r) => setViajes(r.data)).catch(() => {})
    api.get('/camiones/').then((r) => setCamiones(r.data)).catch(() => {})
    api.get('/lecturas/').then((r) => setLecturas(r.data)).catch(() => {})
    api.get('/rutas/').then((r) => setRutas(r.data)).catch(() => {})
    api.get('/alertas/').then((r) => setAlertas(r.data)).catch(() => {})
  }, [])

  if (error) return <p className="error">{error}</p>
  if (!datos) return <p>Cargando…</p>

  const kpis = [
    ['azul', 'camion', datos.camiones_total, 'Camiones en flota', 'camiones'],
    ['verde', 'mapa', datos.camiones_disponibles, 'Disponibles', 'disponibles'],
    ['morado', 'ruta', datos.viajes_programados, 'Viajes programados', 'programados'],
    ['ambar', 'caja', datos.viajes_en_curso + datos.viajes_finalizados, 'Viajes en curso y cerrados', 'enCurso'],
    ['verde', 'frio', datos.temperatura_promedio != null ? `${Number(datos.temperatura_promedio).toFixed(1)} °C` : '—', 'Temperatura promedio', 'temperatura'],
    ['rojo', 'frio', datos.alertas_activas, 'Alertas térmicas activas', 'alertas'],
  ]

  return (
    <>
      <div className="tarjetas">
        {kpis.map(([color, icono, valor, etiqueta, clave]) => (
          <button type="button" className="tarjeta tarjeta-boton" key={etiqueta} onClick={() => setDrawerKpi(clave)}>
            <div className={`icono ${color}`}><Icono nombre={icono} tamano={22} /></div>
            <div><strong>{valor}</strong><span>{etiqueta}</span></div>
          </button>
        ))}
      </div>

      <div className="panel" style={{ marginBottom: '1rem' }}>
        <h3>Ubicación de la flota <span className="contador">· simulación en vivo</span></h3>
        <MapaFlota camiones={camiones} lecturas={lecturas} viajes={viajes} rutas={rutas}
          seleccionadoId={seleccionado?.id} onSeleccionar={setSeleccionado} />
      </div>
      {seleccionado && (
        <DrawerCamion camion={seleccionado} lecturas={lecturas} viajes={viajes}
          onCerrar={() => setSeleccionado(null)} />
      )}
      {drawerKpi && (
        <DrawerKpi tipo={drawerKpi} camiones={camiones} viajes={viajes} lecturas={lecturas}
          alertas={alertas} onCerrar={() => setDrawerKpi(null)} />
      )}

      <div className="paneles">
        <div className="panel">
          <h3>Viajes recientes</h3>
          <table>
            <thead><tr><th>#</th><th>Camión</th><th>Ruta</th><th>Estado</th><th>Total</th></tr></thead>
            <tbody>
              {viajes.slice(0, 6).map((v) => (
                <tr key={v.id}>
                  <td>{v.id}</td><td>{v.camion_nombre}</td><td>{v.ruta_nombre}</td>
                  <td><span className={`badge ${ESTADOS[v.estado] || 'gris'}`}>{v.estado}</span></td>
                  <td>{v.peso_total} kg</td>
                </tr>
              ))}
              {viajes.length === 0 && <tr><td colSpan={5}>Sin viajes registrados</td></tr>}
            </tbody>
          </table>
        </div>
        <div className="panel">
          <h3>Distribución por sede</h3>
          <table>
            <thead><tr><th>Sede</th><th>Camiones</th></tr></thead>
            <tbody>
              {datos.camiones_por_sede.map((s) => (
                <tr key={s.sede}><td>{s.sede}</td><td><strong>{s.total}</strong></td></tr>
              ))}
            </tbody>
          </table>
          <h3 style={{ marginTop: '1rem' }}>Estado de la flota</h3>
          <div style={{ display: 'flex', gap: '.5rem', flexWrap: 'wrap' }}>
            <span className="badge verde">{datos.camiones_disponibles} disponibles</span>
            <span className="badge azul">{datos.camiones_en_ruta} en ruta</span>
            <span className="badge gris">{datos.camiones_total - datos.camiones_disponibles - datos.camiones_en_ruta} sin asignar</span>
          </div>
        </div>
      </div>

      <div className="panel" style={{ marginTop: '1rem' }}>
        <h3>Servicios y beneficios</h3>
        <div className="servicios">
          <div className="servicio">
            <img src="/img/icono-pago.webp" alt="" />
            <div><strong>Pago electrónico seguro</strong><span>Transacciones protegidas de extremo a extremo</span></div>
          </div>
          <div className="servicio">
            <img src="/img/icono-stock.webp" alt="" />
            <div><strong>Disponibilidad en tiempo real</strong><span>Stock actualizado de productos</span></div>
          </div>
          <div className="servicio">
            <img src="/img/icono-certificado.webp" alt="" />
            <div><strong>Certificado de cadena de frío</strong><span>Documentación de cada entrega</span></div>
          </div>
        </div>
      </div>
    </>
  )
}

function etiquetaRelacion(recurso, item) {
  switch (recurso) {
    case 'camiones': return `${item.patente} · ${item.sede}`
    case 'conductores': return `#${item.id} · ${item.nombre || item.username || item.licencia}`
    case 'rutas': return `${item.origen} → ${item.destino}`
    case 'viajes': return `#${item.id} · ${item.camion_nombre || ''} · ${item.estado}`
    case 'usuarios': return `${item.id} · ${item.username} (${item.rol})`
    default: return `#${item.id}`
  }
}

function formatearErrores(datos) {
  if (!datos) return []
  if (typeof datos === 'string') return [datos]
  if (Array.isArray(datos)) return datos.map(String)
  return Object.entries(datos).flatMap(([campo, mensajes]) => {
    const etiqueta = ETIQUETAS[campo] || campo
    const lista = Array.isArray(mensajes) ? mensajes : [mensajes]
    return lista.map((mensaje) => `${etiqueta}: ${typeof mensaje === 'string' ? mensaje : JSON.stringify(mensaje)}`)
  })
}

function Crud({ recurso }) {
  const definicion = RECURSOS.find((r) => r.nombre === recurso)
  const [items, setItems] = useState([])
  const [relaciones, setRelaciones] = useState({})
  const [form, setForm] = useState({})
  const [editando, setEditando] = useState(null)
  const [drawerAbierto, setDrawerAbierto] = useState(false)
  const [campoLibre, setCampoLibre] = useState(null)
  const [cargasSeleccionadas, setCargasSeleccionadas] = useState([])
  const [mostrarNuevaCarga, setMostrarNuevaCarga] = useState(false)
  const [nuevaCarga, setNuevaCarga] = useState({ tipo_producto: '', peso_kg: '', cliente_destinatario: '' })
  const [error, setError] = useState([])

  function vacio() {
    const base = Object.fromEntries(definicion.campos.map((c) => [c.nombre, c.tipo === 'booleano' ? false : '']))
    if (recurso === 'viajes') {
      base.estado = 'Programado'
      const ahora = new Date(Date.now() - new Date().getTimezoneOffset() * 60000)
      base.fecha_programada = ahora.toISOString().slice(0, 16)
    }
    return base
  }

  async function cargar() {
    try { setItems((await api.get(`/${recurso}/`)).data) } catch (e) { setError([String(e.response?.data?.detail || e)]) }
  }

  useEffect(() => {
    cargar()
    async function cargarRelaciones() {
      const fuentes = [...new Set(definicion.campos.filter((c) => c.tipo === 'relacion').map((c) => c.recurso))]
      if (recurso === 'viajes') fuentes.push('cargas')
      const pares = await Promise.all(fuentes.map(async (nombre) => {
        try { return [nombre, (await api.get(`/${nombre}/`)).data] } catch { return [nombre, []] }
      }))
      setRelaciones(Object.fromEntries(pares))
    }
    cargarRelaciones()
  }, [recurso])

  function sugerencias(campo) {
    const fijas = campo.opciones || []
    const usadas = items
      .map((item) => item[campo.nombre])
      .filter((valor) => valor !== null && valor !== undefined && valor !== '')
      .map(String)
    return [...new Set([...fijas, ...usadas])]
  }

  function opcionesRelacion(campo) {
    let lista = relaciones[campo.recurso] || []
    if (recurso === 'viajes' && campo.recurso === 'camiones') {
      lista = lista.filter((camion) => camion.estado === 'Disponible' || camion.id === Number(form.camion))
    }
    if (recurso === 'viajes' && campo.recurso === 'conductores') {
      lista = lista.filter((conductor) => conductor.disponibilidad !== false || conductor.id === Number(form.conductor))
    }
    return lista.map((item) => ({
      valor: item.id, etiqueta: etiquetaRelacion(campo.recurso, item),
    }))
  }

  function abrirCrear() {
    setEditando(null)
    setForm(vacio())
    setCampoLibre(null)
    setCargasSeleccionadas([])
    setError([])
    setDrawerAbierto(true)
  }

  function editar(item) {
    setEditando(item.id)
    setForm(Object.fromEntries(definicion.campos.map((c) => {
      const valor = item[c.nombre] ?? ''
      return [c.nombre, c.tipo === 'fecha' && valor ? String(valor).slice(0, 16) : valor]
    })))
    setCargasSeleccionadas((item.cargas || []).map((carga) => carga.id))
    setCampoLibre(null)
    setError([])
    setDrawerAbierto(true)
  }

  function cerrarDrawer() {
    setDrawerAbierto(false)
    setEditando(null)
    setCampoLibre(null)
    setCargasSeleccionadas([])
    setForm(vacio())
  }

  function cambiar(campo, valor) {
    setForm((prev) => {
      const siguiente = { ...prev, [campo]: valor }
      if (recurso === 'cargas' && campo === 'tipo_producto') {
        const previa = items.find((item) => String(item.tipo_producto).toLowerCase() === String(valor).toLowerCase())
        if (previa) {
          if (!prev.condiciones_conservacion) siguiente.condiciones_conservacion = previa.condiciones_conservacion
          if (!prev.cliente_destinatario) siguiente.cliente_destinatario = previa.cliente_destinatario
        }
      }
      return siguiente
    })
  }

  async function guardar(e) {
    e.preventDefault()
    setError('')
    const payload = {}
    for (const campo of definicion.campos) {
      let valor = form[campo.nombre]
      if (valor === '' || valor === null || valor === undefined) continue
      if (campo.tipo === 'numero' || campo.tipo === 'relacion') valor = Number(valor)
      payload[campo.nombre] = valor
    }
    if (recurso === 'viajes') payload.carga_ids = cargasSeleccionadas
    try {
      if (editando) await api.put(`/${recurso}/${editando}/`, payload)
      else await api.post(`/${recurso}/`, payload)
      cerrarDrawer()
      cargar()
    } catch (err) {
      const errores = formatearErrores(err.response?.data)
      setError(errores.length ? errores : [err.message])
    }
  }

  async function eliminar(item) {
    if (!confirm(`¿Eliminar ${recurso} #${item.id}?`)) return
    setError('')
    try { await api.delete(`/${recurso}/${item.id}/`); cargar() } catch (err) {
      const errores = formatearErrores(err.response?.data)
      setError(errores.length ? errores : ['No se pudo eliminar'])
    }
  }

  async function crearCargaRapida() {
    setError([])
    if (!nuevaCarga.tipo_producto || !nuevaCarga.peso_kg) {
      setError(['Indica al menos el producto y el peso para crear la carga.'])
      return
    }
    try {
      const { data } = await api.post('/cargas/', {
        tipo_producto: nuevaCarga.tipo_producto,
        cantidad: 1,
        peso_kg: Number(nuevaCarga.peso_kg),
        cliente_destinatario: nuevaCarga.cliente_destinatario || 'Cliente por definir',
        condiciones_conservacion: '-22 a -18 °C',
      })
      setRelaciones((prev) => ({ ...prev, cargas: [...(prev.cargas || []), data] }))
      setCargasSeleccionadas((actuales) => [...actuales, data.id])
      setNuevaCarga({ tipo_producto: '', peso_kg: '', cliente_destinatario: '' })
      setMostrarNuevaCarga(false)
    } catch (err) {
      const errores = formatearErrores(err.response?.data)
      setError(errores.length ? errores : [err.message])
    }
  }

  const camionElegido = recurso === 'viajes' && form.camion
    ? (relaciones.camiones || []).find((camion) => camion.id === Number(form.camion))
    : null
  const rutaElegida = recurso === 'viajes' && form.ruta
    ? (relaciones.rutas || []).find((ruta) => ruta.id === Number(form.ruta))
    : null
  const pesoSeleccionado = (relaciones.cargas || [])
    .filter((carga) => cargasSeleccionadas.includes(carga.id))
    .reduce((total, carga) => total + Number(carga.peso_kg), 0)

  return (
    <>
      <div className="titulo-seccion">
        <div>
          <h2>Registros</h2>
          <p className="ayuda">{definicion.descripcion}</p>
        </div>
        <button className="boton-primario" type="button" onClick={abrirCrear}>+ Crear {definicion.singular}</button>
      </div>
      {error.length > 0 && !drawerAbierto && (
        <ul className="error-lista">{error.map((mensaje, indice) => <li key={indice}>{mensaje}</li>)}</ul>
      )}
      <div className="panel">
        <table>
          <thead><tr><th>ID</th>{definicion.campos.map((c) => <th key={c.nombre}>{ETIQUETAS[c.nombre] || c.nombre}</th>)}<th>Acciones</th></tr></thead>
          <tbody>
            {items.map((item) => (
              <tr key={item.id}>
                <td>{item.id}</td>
                {definicion.campos.map((c) => (
                  <td key={c.nombre}>
                    {ESTADOS[item[c.nombre]]
                      ? <span className={`badge ${ESTADOS[item[c.nombre]] || 'gris'}`}>{String(item[c.nombre] ?? '')}</span>
                      : c.tipo === 'booleano' ? (item[c.nombre] ? 'Sí' : 'No')
                      : String(item[c.nombre] ?? '')}
                  </td>
                ))}
                <td>
                  <button onClick={() => editar(item)}>Editar</button>
                  <button className="peligro" onClick={() => eliminar(item)}>Eliminar</button>
                </td>
              </tr>
            ))}
            {items.length === 0 && <tr><td colSpan={definicion.campos.length + 2}>Sin registros</td></tr>}
          </tbody>
        </table>
      </div>

      {drawerAbierto && (
        <div className="drawer-fondo" onClick={cerrarDrawer}>
          <aside className="drawer" onClick={(evento) => evento.stopPropagation()}>
            <header>
              <div>
                <h3>{editando ? `Editar ${definicion.singular} #${editando}` : `Crear ${definicion.singular}`}</h3>
                <span className="contador">{definicion.descripcion}</span>
              </div>
              <button className="cerrar" onClick={cerrarDrawer} type="button">×</button>
            </header>
            <form className="form-drawer" onSubmit={guardar}>
              {recurso === 'cargas' && (
                <img className="miniatura-producto" src={imagenProducto(form.tipo_producto)} alt="" />
              )}
              {definicion.campos.map((c) => {
                if (c.tipo === 'booleano') {
                  return (
                    <label key={c.nombre}><input type="checkbox" checked={!!form[c.nombre]}
                      onChange={(e) => cambiar(c.nombre, e.target.checked)} /> {ETIQUETAS[c.nombre] || c.nombre}</label>
                  )
                }
                if (c.tipo === 'fecha') {
                  return (
                    <input key={c.nombre} type="datetime-local" value={form[c.nombre] ?? ''}
                      onChange={(e) => cambiar(c.nombre, e.target.value)} />
                  )
                }
                if (c.tipo === 'relacion') {
                  return (
                    <select key={c.nombre} value={form[c.nombre] ?? ''}
                      onChange={(e) => cambiar(c.nombre, e.target.value)}>
                      <option value="">{ETIQUETAS[c.nombre] || c.nombre}…</option>
                      {opcionesRelacion(c).map((opcion) => (
                        <option key={opcion.valor} value={opcion.valor}>{opcion.etiqueta}</option>
                      ))}
                    </select>
                  )
                }
                const opciones = [...new Set([...sugerencias(c), form[c.nombre]].filter(Boolean))]
                if (c.tipo === 'lista' && campoLibre !== c.nombre) {
                  return (
                    <select key={c.nombre} value={form[c.nombre] ?? ''}
                      onChange={(e) => {
                        if (e.target.value === '__otro__') {
                          setCampoLibre(c.nombre)
                          cambiar(c.nombre, '')
                        } else {
                          cambiar(c.nombre, e.target.value)
                        }
                      }}>
                      <option value="">{ETIQUETAS[c.nombre] || c.nombre}…</option>
                      {opciones.map((valor) => <option key={valor} value={valor}>{valor}</option>)}
                      <option value="__otro__">Otro… (escribir)</option>
                    </select>
                  )
                }
                return (
                  <span className="campo" key={c.nombre}>
                    <input placeholder={ETIQUETAS[c.nombre] || c.nombre} value={form[c.nombre] ?? ''}
                      onChange={(e) => cambiar(c.nombre, e.target.value)} autoFocus />
                    {c.tipo === 'lista' && (
                      <button type="button" className="enlace" onClick={() => setCampoLibre(null)}>
                        Elegir de la lista
                      </button>
                    )}
                  </span>
                )
              })}
              {recurso === 'viajes' && (
                <div className="cargas-viaje">
                  <strong>Cargas del viaje</strong>
                  <span className="ayuda">Marca las cargas que llevará este viaje. Necesita al menos una para poder iniciar.</span>
                  {(relaciones.cargas || [])
                    .filter((carga) => !carga.viaje || cargasSeleccionadas.includes(carga.id))
                    .map((carga) => {
                      const seleccionada = cargasSeleccionadas.includes(carga.id)
                      return (
                        <label key={carga.id}>
                          <input type="checkbox" checked={seleccionada}
                            onChange={(e) => setCargasSeleccionadas((actuales) => (
                              e.target.checked ? [...actuales, carga.id] : actuales.filter((id) => id !== carga.id)
                            ))} />
                          {carga.tipo_producto} · {carga.peso_kg} kg · {carga.cliente_destinatario}
                        </label>
                      )
                    })}
                  {(relaciones.cargas || []).filter((carga) => !carga.viaje).length === 0 && (
                    <span className="ayuda">No hay cargas libres. Crea una nueva aquí mismo.</span>
                  )}
                  {mostrarNuevaCarga ? (
                    <div className="nueva-carga">
                      <input placeholder="Producto" value={nuevaCarga.tipo_producto}
                        onChange={(e) => setNuevaCarga({ ...nuevaCarga, tipo_producto: e.target.value })} />
                      <input type="number" placeholder="Peso (kg)" value={nuevaCarga.peso_kg}
                        onChange={(e) => setNuevaCarga({ ...nuevaCarga, peso_kg: e.target.value })} />
                      <input placeholder="Cliente (opcional)" value={nuevaCarga.cliente_destinatario}
                        onChange={(e) => setNuevaCarga({ ...nuevaCarga, cliente_destinatario: e.target.value })} />
                      <div className="nueva-carga-acciones">
                        <button type="button" className="secundario" onClick={() => setMostrarNuevaCarga(false)}>Cancelar</button>
                        <button type="button" onClick={crearCargaRapida}>Guardar y seleccionar</button>
                      </div>
                    </div>
                  ) : (
                    <button type="button" className="enlace" onClick={() => setMostrarNuevaCarga(true)}>+ Crear carga nueva</button>
                  )}
                </div>
              )}
              {camionElegido && (
                <p className="ayuda">Camión {camionElegido.patente}: capacidad {camionElegido.capacidad_carga_kg} kg · sede {camionElegido.sede} · {camionElegido.estado}</p>
              )}
              {recurso === 'viajes' && cargasSeleccionadas.length > 0 && (
                <p className="ayuda">Peso seleccionado: {pesoSeleccionado.toFixed(0)} kg{camionElegido ? ` de ${camionElegido.capacidad_carga_kg} kg de capacidad` : ''}</p>
              )}
              {rutaElegida && (
                <p className="ayuda">Ruta {rutaElegida.origen} → {rutaElegida.destino}: {rutaElegida.distancia_km} km · {rutaElegida.duracion_min} min</p>
              )}
              {error.length > 0 && (
                <ul className="error-lista">{error.map((mensaje, indice) => <li key={indice}>{mensaje}</li>)}</ul>
              )}
              <div className="acciones">
                <button type="button" className="secundario" onClick={cerrarDrawer}>Cancelar</button>
                <button type="submit">{editando ? 'Guardar cambios' : 'Crear'}</button>
              </div>
            </form>
          </aside>
        </div>
      )}
    </>
  )
}

function Termico() {
  const [lecturas, setLecturas] = useState([])
  const [alertas, setAlertas] = useState([])
  const [viajes, setViajes] = useState([])
  const [camiones, setCamiones] = useState([])
  const [camionFiltro, setCamionFiltro] = useState('')
  const [form, setForm] = useState({ viaje: '', temperatura: '', fecha_hora: '' })
  const [error, setError] = useState('')

  async function cargar() {
    try {
      const [respuesta_lecturas, respuesta_alertas, respuesta_viajes, respuesta_camiones] = await Promise.all([
        api.get('/lecturas/'), api.get('/alertas/'), api.get('/viajes/'), api.get('/camiones/'),
      ])
      setLecturas(respuesta_lecturas.data)
      setAlertas(respuesta_alertas.data)
      setViajes(respuesta_viajes.data)
      setCamiones(respuesta_camiones.data)
    } catch (err) {
      setError(String(err.response?.data?.detail || err))
    }
  }

  useEffect(() => { cargar() }, [])

  async function registrar(evento) {
    evento.preventDefault()
    setError('')
    if (!form.viaje || form.temperatura === '') {
      setError('Selecciona un viaje e ingresa una temperatura.')
      return
    }
    const datos = {
      viaje: Number(form.viaje),
      temperatura: Number(form.temperatura),
      fecha_hora: form.fecha_hora || new Date().toISOString(),
    }
    try {
      await api.post('/lecturas/', datos)
      setForm({ ...form, temperatura: '', fecha_hora: '' })
      cargar()
    } catch (err) {
      setError(JSON.stringify(err.response?.data || err.message))
    }
  }

  async function resolver(alerta) {
    try {
      await api.patch(`/alertas/${alerta.id}/`, { estado: 'Resuelta' })
      cargar()
    } catch (err) {
      setError(JSON.stringify(err.response?.data || err.message))
    }
  }

  const viajesDisponibles = camionFiltro
    ? viajes.filter((viaje) => viaje.camion_nombre === camionFiltro)
    : viajes
  const lecturasVisibles = camionFiltro
    ? lecturas.filter((lectura) => lectura.camion_patente === camionFiltro)
    : lecturas
  const alertasVisibles = camionFiltro
    ? alertas.filter((alerta) => alerta.camion_patente === camionFiltro)
    : alertas

  return (
    <>
      {error && <p className="error">{error}</p>}
      <form className="form-termico" onSubmit={registrar}>
        <select value={camionFiltro} onChange={(e) => { setCamionFiltro(e.target.value); setForm({ ...form, viaje: '' }) }}>
          <option value="">Todos los camiones</option>
          {camiones.map((camion) => (
            <option key={camion.id} value={camion.patente}>
              {camion.patente} · {camion.sede} · {camion.estado}
            </option>
          ))}
        </select>
        <select value={form.viaje} onChange={(e) => setForm({ ...form, viaje: e.target.value })}>
          <option value="">Viaje…</option>
          {viajesDisponibles.map((v) => <option key={v.id} value={v.id}>#{v.id} · {v.camion_nombre}</option>)}
        </select>
        <input type="number" step="0.1" placeholder="Temperatura °C" value={form.temperatura}
          onChange={(e) => setForm({ ...form, temperatura: e.target.value })} />
        <input type="datetime-local" value={form.fecha_hora}
          onChange={(e) => setForm({ ...form, fecha_hora: e.target.value })} />
        <button type="submit">Registrar lectura</button>
      </form>

      <div className="paneles">
        <div className="panel">
          <h3>Lecturas ({lecturasVisibles.length}){camionFiltro && ` · ${camionFiltro}`}</h3>
          <table>
            <thead><tr><th>#</th><th>Camión</th><th>Viaje</th><th>°C</th><th>Fecha</th><th>Estado</th></tr></thead>
            <tbody>
              {lecturasVisibles.map((lectura) => (
                <tr key={lectura.id}>
                  <td>{lectura.id}</td>
                  <td>{lectura.camion_patente}</td>
                  <td>{lectura.viaje}</td>
                  <td className="temperatura">{Number(lectura.temperatura).toFixed(1)}</td>
                  <td>{new Date(lectura.fecha_hora).toLocaleString('es-CL')}</td>
                  <td><span className={`badge ${ESTADOS[lectura.estado] || 'gris'}`}>{lectura.estado}</span></td>
                </tr>
              ))}
              {lecturasVisibles.length === 0 && <tr><td colSpan={6}>Sin lecturas registradas</td></tr>}
            </tbody>
          </table>
        </div>
        <div className="panel">
          <h3>Alertas ({alertasVisibles.length}){camionFiltro && ` · ${camionFiltro}`}</h3>
          <table>
            <thead><tr><th>Tipo</th><th>Camión</th><th>Máx.</th><th>Estado</th><th></th></tr></thead>
            <tbody>
              {alertasVisibles.map((alerta) => (
                <tr key={alerta.id}>
                  <td><span className={`badge ${ESTADOS_ALERTA[alerta.tipo] || 'rojo'}`}>{alerta.tipo}</span></td>
                  <td>{alerta.camion_patente}</td>
                  <td className="temperatura">{Number(alerta.temperatura_maxima).toFixed(1)}</td>
                  <td>{alerta.estado}</td>
                  <td>{alerta.estado === 'Activa' && <button className="resolver" onClick={() => resolver(alerta)}>Resolver</button>}</td>
                </tr>
              ))}
              {alertasVisibles.length === 0 && <tr><td colSpan={5}>Sin alertas</td></tr>}
            </tbody>
          </table>
        </div>
      </div>
    </>
  )
}

function RutaProtegida({ children }) {
  return localStorage.getItem('access') ? children : <Navigate to="/login" replace />
}

function PaginaDashboard() {
  return <RutaProtegida><Layout titulo="Panel de Operaciones" subtitulo="Monitoreo en tiempo real de la flota"><Dashboard /></Layout></RutaProtegida>
}

function PaginaCrud({ recurso }) {
  const definicion = RECURSOS.find((r) => r.nombre === recurso)
  return <RutaProtegida><Layout titulo={definicion.titulo} subtitulo={definicion.subtitulo}><Crud recurso={recurso} /></Layout></RutaProtegida>
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/" element={<RutaProtegida><Layout titulo="Panel de Operaciones" subtitulo="Monitoreo en tiempo real de la flota"><Dashboard /></Layout></RutaProtegida>} />
        <Route path="/dashboard" element={<PaginaDashboard />} />
        <Route path="/temperaturas" element={<RutaProtegida><Layout titulo="Monitoreo térmico" subtitulo="Módulo B · Lecturas y alertas de cadena de frío"><Termico /></Layout></RutaProtegida>} />
        {RECURSOS.map((r) => (
          <Route key={r.nombre} path={`/${r.nombre}`} element={<PaginaCrud recurso={r.nombre} />} />
        ))}
      </Routes>
    </BrowserRouter>
  )
}
