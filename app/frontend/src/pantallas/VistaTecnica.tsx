// Vista técnica (legacy): la pantalla original del pronóstico a 3 km (T, HR, viento).
// Solo se abre con #tecnico. La barra superior y los avisos de error están en App.tsx.
import { useEffect, useRef, useState, type CSSProperties } from "react";
import { api, DEMO, type Campo, type Meta, type Serie, type VarKey } from "../api";
import HeatMap, { type Pixel } from "../componentes/HeatMap";
import * as f from "../formato";

const VARIABLES: { key: VarKey; nombre: string; unidad: string }[] = [
  { key: "T", nombre: "Temperatura", unidad: "°C" },
  { key: "RH", nombre: "Humedad", unidad: "%" },
  { key: "VEL", nombre: "Viento", unidad: "m/s" },
  { key: "U", nombre: "Viento U", unidad: "" },
  { key: "V", nombre: "Viento V", unidad: "" },
];

// Con ?demo en la URL (DEMO, en api.ts) se ve un mapa falso sin necesidad de correr la API

// Mapa falso de 70 x 35: frío en una franja diagonal ("cordillera")
function mapaFalso(): number[][] {
  return Array.from({ length: 70 }, (_, i) =>
    Array.from({ length: 35 }, (_, j) => 15 - 25 * Math.exp(-(((j - i / 2) / 4) ** 2))));
}

function pixelMasCercano(meta: Meta, la: number, lo: number): Pixel {
  const cerca = (arr: number[], v: number) =>
    arr.reduce((best, x, k) => (Math.abs(x - v) < Math.abs(arr[best] - v) ? k : best), 0);
  return { i: cerca(meta.lats, la), j: cerca(meta.lons, lo) };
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
// Vista técnica
// ---------------------------------------------------------------------------
// App.tsx solo la muestra cuando /api/estado dice que hay predicciones.
// Los errores generales se avisan con onError (App muestra el aviso común).
export default function VistaTecnica({ onError }: { onError: (mensaje: string) => void }) {
  const [meta, setMeta] = useState<Meta | null>(null);
  const setErrorGeneral = onError;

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

  // 1) Al cargar: meta -> punto más frío como selección inicial (App ya consultó /api/estado)
  useEffect(() => {
    if (DEMO) return; // en modo demo se muestra el mapa falso, sin llamar a la API
    if (iniciado.current) return; // evita la doble ejecución de StrictMode en desarrollo
    iniciado.current = true;
    (async () => {
      try {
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
      <section className="map-panel">
        <p className="eyebrow">DATOS SINTÉTICOS</p>
        <HeatMap meta={meta} campo={campo} variable="T" sel={null} onSelect={() => {}} />
      </section>
    );
  }

  return (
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
  );
}
