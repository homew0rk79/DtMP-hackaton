import { useEffect, useMemo, useRef, useState, type CSSProperties, type MouseEvent } from "react";
import { api, type Campo, type Estado, type Meta, type Serie, type VarKey } from "./api";
import * as f from "./formato";

const VARIABLES: { key: VarKey; nombre: string; unidad: string }[] = [
  { key: "T", nombre: "Temperatura", unidad: "°C" },
  { key: "RH", nombre: "Humedad", unidad: "%" },
  { key: "VEL", nombre: "Viento", unidad: "m/s" },
  { key: "U", nombre: "Viento U", unidad: "" },
  { key: "V", nombre: "Viento V", unidad: "" },
];

// Agregar ?demo a la URL para ver un mapa falso sin necesidad de correr la API
const DEMO = new URLSearchParams(location.search).has("demo");

// Mapa falso de 70 x 35: frío en una franja diagonal ("cordillera")
function mapaFalso(): number[][] {
  return Array.from({ length: 70 }, (_, i) =>
    Array.from({ length: 35 }, (_, j) => 15 - 25 * Math.exp(-(((j - i / 2) / 4) ** 2))));
}

const FILAS = 70; // latitudes (fila 0 = sur)
const COLS = 35; // longitudes (columna 0 = oeste)

interface Pixel { i: number; j: number } // i = fila (0 = sur), j = columna (0 = oeste)

function pixelMasCercano(meta: Meta, la: number, lo: number): Pixel {
  const cerca = (arr: number[], v: number) =>
    arr.reduce((best, x, k) => (Math.abs(x - v) < Math.abs(arr[best] - v) ? k : best), 0);
  return { i: cerca(meta.lats, la), j: cerca(meta.lons, lo) };
}

// ---------------------------------------------------------------------------
// Ícono
// ---------------------------------------------------------------------------
function MountainMark() {
  return (
    <svg viewBox="0 0 28 28" aria-hidden="true">
      <path d="M3 22 11.2 7l3.2 5.6L17.2 9 25 22H3Z" />
      <path d="m8.7 11.7 2.5 2 2-1.7m1.2.6 2 2 2.2-2.4" />
    </svg>
  );
}

// ---------------------------------------------------------------------------
// Mapa 70 x 35
// ---------------------------------------------------------------------------
function HeatMap({
  meta, campo, variable, sel, onSelect,
}: {
  meta: Meta;
  campo: Campo;
  variable: VarKey;
  sel: Pixel | null;
  onSelect: (p: Pixel) => void;
}) {
  const escala = f.ESCALAS[variable];

  // Se invierte el eje Y del SVG para que la fila 0 quede abajo (sur) y la fila 69 arriba (norte)
  const celdas = useMemo(() => {
    const out = [];
    for (let i = 0; i < FILAS; i++) {
      for (let j = 0; j < COLS; j++) {
        out.push(
          <rect key={i * COLS + j} x={j} y={FILAS - 1 - i} width="1.04" height="1.04"
            fill={f.colorDe(campo.z[i]?.[j] ?? null, escala)} />,
        );
      }
    }
    return out;
  }, [campo, escala]);

  const latTicks = f.linspace(meta.lats[FILAS - 1], meta.lats[0], 4); // de norte a sur
  const lonTicks = f.linspace(meta.lons[0], meta.lons[COLS - 1], 3);
  const valores = f.linspace(escala.max, escala.min, 5);

  function click(e: MouseEvent<SVGSVGElement>) {
    const r = e.currentTarget.getBoundingClientRect();
    const j = Math.min(COLS - 1, Math.max(0, Math.floor(((e.clientX - r.left) / r.width) * COLS)));
    const filaSvg = Math.min(FILAS - 1, Math.max(0, Math.floor(((e.clientY - r.top) / r.height) * FILAS)));
    onSelect({ i: FILAS - 1 - filaSvg, j });
  }

  const valorSel = sel ? campo.z[sel.i]?.[sel.j] ?? null : null;

  return (
    <div className="map-layout">
      <div className="lat-axis" aria-hidden="true">
        {latTicks.map((v) => <span key={v}>{f.num(v, 1)}°</span>)}
      </div>
      <div className="map-wrap">
        <div className="heatmap-box">
          <svg className="heatmap" viewBox={`0 0 ${COLS} ${FILAS}`} preserveAspectRatio="none"
            role="img" aria-label="Mapa del pronóstico a 3 km" onClick={click}>
            <rect width={COLS} height={FILAS} fill={f.SIN_DATO} />
            <g>{celdas}</g>
            <g className="grid-lines" stroke="rgba(255,255,255,.14)" strokeWidth=".1">
              <path d="M0 17.5h35M0 35h35M0 52.5h35M8.75 0v70M17.5 0v70M26.25 0v70" />
            </g>
            {sel && (
              <g transform={`translate(${sel.j + 0.5} ${FILAS - 1 - sel.i + 0.5})`} className="map-marker">
                <circle r="1.75" fill="#0E1116" stroke="#E6EDF3" strokeWidth=".45" />
                <circle r=".58" fill="#4AA3FF" />
              </g>
            )}
          </svg>
          {sel && (
            <div className="map-tooltip" style={{
              left: `${((sel.j + 0.5) / COLS) * 100}%`,
              top: `${((FILAS - 1 - sel.i + 0.5) / FILAS) * 100}%`,
              transform: `translate(${sel.j > COLS * 0.6 ? "calc(-100% - 12px)" : "12px"}, ${sel.i > FILAS * 0.9 ? "10%" : "-110%"})`,
            }}>
              <strong>{f.num(valorSel, 1)} {campo.unidad}</strong>
              <span>{f.miles(meta.dem[sel.i][sel.j])} m</span>
            </div>
          )}
        </div>
        <div className="lon-axis" aria-hidden="true">
          {lonTicks.map((v) => <span key={v}>{f.num(v, 2)}°</span>)}
        </div>
      </div>
      <div className="legend" aria-label="Escala de colores">
        <span className="legend-unit">{campo.unidad}</span>
        <div className="legend-content">
          <div className="legend-bar" style={{ background: f.degradado(escala) }} />
          <div className="legend-values">
            {valores.map((v) => <span key={v}>{f.num(v, 0)}</span>)}
          </div>
        </div>
      </div>
    </div>
  );
}

// ---------------------------------------------------------------------------
// Curva de temperatura del punto seleccionado
// ---------------------------------------------------------------------------
const W = 800;
const H = 180;

function ForecastChart({ serie, horaActual }: { serie: Serie; horaActual: number }) {
  const T = serie.series.T;
  const n = T.length;
  const validos = T.filter((v): v is number => v !== null);
  const yMax = Math.max(Math.ceil(Math.max(...validos)) + 1, 1);
  const yMin = Math.min(Math.floor(Math.min(...validos)) - 1, -1);
  const x = (k: number) => (n > 1 ? (k / (n - 1)) * W : W / 2);
  const y = (v: number) => 10 + ((yMax - v) / (yMax - yMin)) * (H - 20);

  let d = "";
  let nuevo = true;
  T.forEach((v, k) => {
    if (v === null) { nuevo = true; return; }
    d += `${nuevo ? "M" : "L"}${x(k).toFixed(1)} ${y(v).toFixed(1)} `;
    nuevo = false;
  });

  const kMin = T.reduce<number>((best, v, k) => (v !== null && (T[best] === null || v < (T[best] as number)) ? k : best), 0);
  const y0 = y(0);
  const etiquetasX = [...new Set(f.linspace(0, n - 1, 5).map(Math.round))];
  // posición vertical en el área del gráfico (el contenedor tiene 19 px de etiquetas abajo)
  const topDe = (yv: number) => `calc(${(yv / H).toFixed(4)} * (100% - 19px))`;
  const leftDe = (k: number) => `calc(34px + ${(x(k) / W).toFixed(4)} * (100% - 34px))`;

  return (
    <div className="chart-wrap">
      <div className="chart-y-labels" aria-hidden="true">
        {[yMax, 0, yMin]
          // no mostrar una etiqueta extrema si queda pegada a la de 0°
          .filter((v) => v === 0 || Math.abs(y(v) - y0) > H * 0.12)
          .map((v) => (
          <span key={v} className="ylab" style={{ top: `${((y(v) / H) * 100).toFixed(2)}%` }}>{f.num(v, 0)}°</span>
        ))}
      </div>
      <svg className="chart" viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="none" role="img"
        aria-label="Evolución de la temperatura en el punto seleccionado">
        <defs>
          <clipPath id="bajo-cero"><rect x="0" y={y0} width={W} height={H - y0} /></clipPath>
        </defs>
        <g className="chart-grid">
          <path d={`M0 ${y(yMax)}H${W}M0 ${y(yMin)}H${W}`} />
          <path className="zero-line" d={`M0 ${y0}H${W}`} />
          <path className="now-line" d={`M${x(horaActual)} 0V${H}`} />
        </g>
        <path className="temperature-line" d={d} />
        <path className="temperature-line cold" clipPath="url(#bajo-cero)" d={d} />
      </svg>
      {T[kMin] !== null && (
        <span className="chart-dot" style={{ left: leftDe(kMin), top: topDe(y(T[kMin] as number)) }} />
      )}
      <div className="chart-x-labels" aria-hidden="true">
        {etiquetasX.map((k) => <span key={k}>{f.horaCorta(serie.horas_lima[k])}</span>)}
      </div>
    </div>
  );
}

function DetailPanel({
  serie, cargando, error, horaActual, onClose,
}: {
  serie: Serie | null;
  cargando: boolean;
  error: string | null;
  horaActual: number;
  onClose: () => void;
}) {
  let contenido;
  if (error) contenido = <p className="panel-msg">No se pudo cargar este punto: {error}</p>;
  else if (!serie) contenido = <p className="panel-msg">{cargando ? "Cargando…" : "Haz clic en el mapa para elegir un punto."}</p>;
  else {
    const { T, RH, VEL } = serie.series;
    const idxExtremo = (arr: (number | null)[], cmp: (a: number, b: number) => boolean) =>
      arr.reduce<number>((best, v, k) => (v !== null && (arr[best] === null || cmp(v, arr[best] as number)) ? k : best), 0);
    const kMin = idxExtremo(T, (a, b) => a < b);
    const kVel = idxExtremo(VEL, (a, b) => a > b);
    const rh = RH.filter((v): v is number => v !== null);
    const rhMedia = rh.length ? rh.reduce((a, b) => a + b, 0) / rh.length : null;

    contenido = (
      <div className="detail-grid">
        <ForecastChart serie={serie} horaActual={horaActual} />
        <div className="stat-grid">
          <article className="stat-card">
            <p>Mínima</p><strong>{f.num(T[kMin], 1)} <small>°C</small></strong>
            <span>{f.horaLarga(serie.horas_lima[kMin])}</span>
          </article>
          <article className="stat-card">
            <p>Humedad media</p><strong>{f.num(rhMedia, 0)} <small>%</small></strong>
            <span>Todo el periodo</span>
          </article>
          <article className="stat-card">
            <p>Viento máximo</p><strong>{f.num(VEL[kVel], 1)} <small>m/s</small></strong>
            <span>{f.horaLarga(serie.horas_lima[kVel])}</span>
          </article>
        </div>
      </div>
    );
  }

  return (
    <section className="detail-panel" aria-label="Pronóstico del punto seleccionado">
      <button className="sheet-handle" onClick={onClose} aria-label="Cerrar panel" />
      <div className="detail-heading">
        <div>
          <p className="eyebrow">PUNTO SELECCIONADO</p>
          <h2>Pronóstico en este punto</h2>
        </div>
        {serie && (
          <div className="coordinates">
            <span>{f.lat(serie.pixel.lat)}</span>
            <span>{f.lon(serie.pixel.lon)}</span>
            <span>{f.miles(serie.pixel.altitud_m)} m</span>
          </div>
        )}
      </div>
      {contenido}
    </section>
  );
}

// ---------------------------------------------------------------------------
// App
// ---------------------------------------------------------------------------
export default function App() {
  const [estado, setEstado] = useState<Estado | null>(null);
  const [meta, setMeta] = useState<Meta | null>(null);
  const [errorGeneral, setErrorGeneral] = useState<string | null>(null);

  const [variable, setVariable] = useState<VarKey>("T");
  const [hora, setHora] = useState(0);
  const [campo, setCampo] = useState<Campo | null>(null);

  const [sel, setSel] = useState<Pixel | null>(null);
  const [serie, setSerie] = useState<Serie | null>(null);
  const [cargandoSerie, setCargandoSerie] = useState(false);
  const [errorSerie, setErrorSerie] = useState<string | null>(null);
  // En el celular el panel es una hoja que tapa el mapa: empieza cerrado y se abre al tocar un punto
  const [showDetails, setShowDetails] = useState(() => window.innerWidth > 900);
  const iniciado = useRef(false);

  // 1) Al cargar: estado -> meta -> punto más frío como selección inicial
  useEffect(() => {
    if (iniciado.current) return; // evita la doble ejecución de StrictMode en desarrollo
    iniciado.current = true;
    (async () => {
      try {
        const e = await api.estado();
        setEstado(e);
        if (!e.hay_prediccion) return;
        const m = await api.meta();
        setMeta(m);
        setHora(Math.min(2, m.horas_lima.length - 1)); // las 2 primeras horas son pasadas
        const h = await api.heladas();
        setSel(pixelMasCercano(m, h.punto_mas_frio.lat, h.punto_mas_frio.lon));
      } catch (err) {
        setErrorGeneral(err instanceof Error ? err.message : String(err));
      }
    })();
  }, []);

  // 2) Mapa: cada vez que cambian la variable o la hora
  useEffect(() => {
    if (!meta) return;
    const ctrl = new AbortController();
    api.campo(variable, hora, ctrl.signal)
      .then(setCampo)
      .catch((err) => { if (err.name !== "AbortError") setErrorGeneral(err.message); });
    return () => ctrl.abort();
  }, [meta, variable, hora]);

  // 3) Serie: cada vez que cambia el punto seleccionado
  useEffect(() => {
    if (!meta || !sel) return;
    const ctrl = new AbortController();
    setCargandoSerie(true);
    setErrorSerie(null);
    api.serie(meta.lats[sel.i], meta.lons[sel.j], ctrl.signal)
      .then((s) => { setSerie(s); setCargandoSerie(false); })
      .catch((err) => {
        if (err.name !== "AbortError") { setErrorSerie(err.message); setCargandoSerie(false); }
      });
    return () => ctrl.abort();
  }, [meta, sel]);

  const nHoras = meta?.horas_lima.length ?? 0;
  const infoVar = meta?.variables[variable];

  // Marcas de día en el slider: en cada medianoche
  const medianoches = meta
    ? meta.horas_lima.map((h, k) => ({ h, k })).filter(({ h }) => h.endsWith("00:00"))
    : [];
  const marcas = medianoches.length || !meta ? medianoches : [{ h: meta.horas_lima[0], k: 0 }];

  function seleccionar(p: Pixel) {
    setSel(p);
    setShowDetails(true);
  }

  if (DEMO) {
    const campo = { var: "T", unidad: "°C", hora_utc: "", hora_lima: "", min: -10, max: 15, z: mapaFalso() } as Campo;
    const meta = {
      lats: f.linspace(-10.05, -8.17, 70), lons: f.linspace(-78.05, -77.12, 35),
      dem: Array.from({ length: 70 }, () => Array(35).fill(0)),
    } as unknown as Meta;
    return (
      <main className="app-shell"><div className="content"><section className="map-panel">
        <p className="eyebrow">DATOS SINTÉTICOS</p>
        <HeatMap meta={meta} campo={campo} variable="T" sel={null} onSelect={() => {}} />
      </section></div></main>
    );
  }

  return (
    <main className="app-shell">
      <header className="topbar">
        <a className="brand" href="#" aria-label="Inicio">
          <span className="brand-mark"><MountainMark /></span>
          <span>Pronóstico 3 km <i>·</i> Cordillera Blanca</span>
        </a>
        <div className="status">
          <span className={`status-dot ${estado?.hay_prediccion ? "" : "off"}`} />
          {estado?.hay_prediccion && estado.actualizado
            ? <>Actualizado {f.actualizado(estado.actualizado)} <i>·</i> {estado.n_horas} horas</>
            : errorGeneral ? "Sin conexión" : estado ? "Sin predicciones" : "Conectando…"}
        </div>
      </header>

      <div className="content">
        {errorGeneral || (estado && !estado.hay_prediccion) ? (
          <section className="notice">
            <p className="eyebrow">{errorGeneral ? "ERROR" : "SIN DATOS"}</p>
            {errorGeneral ? (
              <>
                <h2>No se pudo conectar con la API</h2>
                <p>{errorGeneral}</p>
                <p>¿Está corriendo <code>uvicorn app.api.main:app --reload</code> en la raíz del repositorio?</p>
              </>
            ) : (
              <>
                <h2>Aún no hay predicciones</h2>
                <p>Genera <code>app/salidas/prediccion.npz</code> con <code>python app/ejemplo_producto.py</code> y recarga la página.</p>
              </>
            )}
          </section>
        ) : (
          <>
            <section className="controls-panel" aria-label="Controles del pronóstico">
              <div className="variable-block">
                <label>VARIABLE</label>
                <div className="segmented">
                  {VARIABLES.map((v) => (
                    <button key={v.key} className={variable === v.key ? "active" : ""} onClick={() => setVariable(v.key)}>
                      {v.nombre}{v.unidad && <span>{v.unidad}</span>}
                    </button>
                  ))}
                </div>
              </div>
              <div className="timeline-block">
                <div className="time-heading">
                  <label>HORA DEL PRONÓSTICO</label>
                  <strong>
                    {meta ? f.horaLarga(meta.horas_lima[hora]) : "—"} <span>hora de Lima</span>
                  </strong>
                </div>
                <input
                  className="time-range"
                  type="range"
                  min={0}
                  max={Math.max(nHoras - 1, 0)}
                  step={1}
                  value={hora}
                  disabled={!meta}
                  onChange={(e) => setHora(Number(e.target.value))}
                  style={{ "--range-progress": `${nHoras > 1 ? (hora / (nHoras - 1)) * 100 : 0}%` } as CSSProperties}
                  aria-label="Hora del pronóstico"
                />
                <div className="day-marks">
                  {marcas.map(({ h, k }) => (
                    <span key={k} style={{ left: `${nHoras > 1 ? (k / (nHoras - 1)) * 100 : 0}%` }}>{f.dia(h)}</span>
                  ))}
                </div>
              </div>
            </section>

            <section className="map-panel">
              <div className="map-heading">
                <div>
                  <p className="eyebrow">{infoVar ? infoVar.nombre.toUpperCase() : "CARGANDO"} · 3 KM</p>
                  <h1>Cordillera Blanca</h1>
                </div>
                <div className="map-meta"><span>Resolución 3 km</span><span>70 × 35 celdas</span></div>
              </div>
              {meta && campo ? (
                <HeatMap meta={meta} campo={campo} variable={variable} sel={sel} onSelect={seleccionar} />
              ) : (
                <p className="panel-msg">Cargando mapa…</p>
              )}
              <p className="map-note">Haz clic en cualquier punto para explorar el pronóstico local</p>
            </section>

            {showDetails && (
              <DetailPanel serie={serie} cargando={cargandoSerie} error={errorSerie}
                horaActual={hora} onClose={() => setShowDetails(false)} />
            )}
          </>
        )}
      </div>
    </main>
  );
}
