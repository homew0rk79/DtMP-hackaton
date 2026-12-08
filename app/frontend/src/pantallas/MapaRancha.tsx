// Mapa del valle con el riesgo de rancha (regla CARAH) por píxel de 3 km, de /api/rancha/mapa.
// Los pueblos van como puntos de su color; solo el seleccionado muestra su nombre. Seleccionar un
// pueblo aquí NO cambia el pueblo de "Mi alerta" ni lo guarda en el celular: es solo para ubicarlo.
// En los datos la fila 0 es el SUR: HeatMap y posicion() ya invierten el eje (y SVG = 69 − i).
import { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import {
  api, type CausaRancha, type ColorRancha, type MapaRancha as MapaRanchaDatos, type Meta, type VentanaRancha, type Zona,
} from "../api";
import HeatMap, { COLS, posicion, type Pixel } from "../componentes/HeatMap";
import * as f from "../formato";
import { leerZonaGuardada } from "./MiAlerta";

// Categorías del mapa: el verde por frío se separa porque ahí la rancha no prospera (> ~4 000 m)
type Categoria = ColorRancha | "frio";

const CATEGORIAS: { c: Categoria; texto: string; color: string }[] = [
  { c: "rojo", texto: "Riesgo", color: "#e5534b" },
  { c: "amarillo", texto: "Cuidado", color: "#e3b341" },
  { c: "verde", texto: "Sin riesgo", color: "#3fb950" },
  { c: "frio", texto: "Sin riesgo por frío", color: "#6e9bd1" },
];
const COLOR: Record<Categoria, string> = Object.fromEntries(CATEGORIAS.map((x) => [x.c, x.color])) as Record<Categoria, string>;
const TEXTO: Record<Categoria, string> = Object.fromEntries(CATEGORIAS.map((x) => [x.c, x.texto])) as Record<Categoria, string>;

/** Color de un pueblo: las variables --rojo, --amarillo, --verde y --frio de index.css. */
const colorPueblo = (c: Categoria) => `var(--${c})`;

const VENTANAS: { v: VentanaRancha; texto: string }[] = [
  { v: "24h", texto: "24 horas" },
  { v: "48h", texto: "48 horas" },
];

function categoria(color: ColorRancha, causa: CausaRancha | null): Categoria {
  return color === "verde" && causa === "frio" ? "frio" : color;
}

function pixelMasCercano(meta: Meta, la: number, lo: number): Pixel {
  const cerca = (arr: number[], v: number) =>
    arr.reduce((best, x, k) => (Math.abs(x - v) < Math.abs(arr[best] - v) ? k : best), 0);
  return { i: cerca(meta.lats, la), j: cerca(meta.lons, lo) };
}

export default function MapaRancha() {
  const [meta, setMeta] = useState<Meta | null>(null);
  const [mapa, setMapa] = useState<MapaRanchaDatos | null>(null);
  const [zonas, setZonas] = useState<Zona[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [ventana, setVentana] = useState<VentanaRancha>("48h"); // el semáforo de Mi alerta usa 48 h
  // Una sola selección a la vez: un píxel tocado (sel) o un pueblo (elegido), nunca los dos.
  const [sel, setSel] = useState<Pixel | null>(null);
  // Pueblo seleccionado en ESTA pantalla. Empieza en el pueblo guardado, pero no se guarda.
  const [elegido, setElegido] = useState<string | null>(leerZonaGuardada);
  const [etiquetaIzq, setEtiquetaIzq] = useState(false);
  const [altoMapa, setAltoMapa] = useState<number | null>(null);
  const panelRef = useRef<HTMLElement>(null);
  const botonRef = useRef<HTMLButtonElement>(null);
  const etiquetaRef = useRef<HTMLSpanElement>(null);

  useEffect(() => {
    const ctrl = new AbortController();
    Promise.all([api.meta(), api.ranchaMapa(ctrl.signal), api.zonas(ctrl.signal)])
      .then(([m, r, z]) => { setMeta(m); setMapa(r); setZonas(z); })
      .catch((err) => { if (err.name !== "AbortError") setError(err.message); });
    return () => ctrl.abort();
  }, []);

  const w = mapa?.ventanas[ventana];

  const colores = useMemo(
    () => w?.color.map((fila, i) => fila.map((c, j) => COLOR[categoria(c, w.causa[i][j])])) ?? null,
    [w],
  );

  // Pueblos en su píxel, con la categoría de la ventana elegida (mismo orden que /api/zonas)
  const pueblos = useMemo(() => {
    if (!meta || !w) return [];
    return zonas.map((z) => {
      const p = pixelMasCercano(meta, z.lat, z.lon);
      return { ...z, p, cat: categoria(w.color[p.i][p.j], w.causa[p.i][p.j]) };
    });
  }, [meta, w, zonas]);

  // Si el pueblo guardado no está en la lista, no hay ninguno seleccionado
  const seleccionado = pueblos.find((z) => z.nombre === elegido)?.nombre ?? null;

  // La etiqueta va a la derecha del punto; si se saldría del borde derecho del mapa, a la izquierda
  useLayoutEffect(() => {
    const medir = () => {
      const boton = botonRef.current;
      const etiqueta = etiquetaRef.current;
      const caja = boton?.offsetParent?.getBoundingClientRect();
      if (!boton || !etiqueta || !caja) return;
      setEtiquetaIzq(boton.getBoundingClientRect().right + etiqueta.offsetWidth > caja.right);
    };
    medir();
    window.addEventListener("resize", medir);
    return () => window.removeEventListener("resize", medir);
  }, [seleccionado, pueblos]);

  // La lista no es más alta que el mapa: se mide el mapa y la lista hace scroll si no cabe
  const cargado = colores !== null;
  useEffect(() => {
    const svg = panelRef.current?.querySelector(".heatmap");
    if (!svg) return;
    const obs = new ResizeObserver(() => setAltoMapa(svg.getBoundingClientRect().height));
    obs.observe(svg);
    return () => obs.disconnect();
  }, [cargado]);

  /** Seleccionar un pueblo (en el mapa o en la lista) quita el píxel tocado. */
  function elegir(nombre: string) {
    setSel(null);
    if (nombre !== seleccionado) setElegido(nombre);
  }

  /** Tocar un píxel quita la selección de pueblo. */
  function tocarPixel(p: Pixel) {
    setSel(p);
    setElegido(null);
  }

  if (error) return <p className="alerta-msg">No se pudo cargar el mapa de rancha: {error}</p>;
  if (!meta || !mapa || !w || !colores) return <p className="alerta-msg">Cargando mapa…</p>;

  const tooltip = (p: Pixel) => {
    const color = w.color[p.i][p.j];
    const cat = categoria(color, w.causa[p.i][p.j]);
    const horas =
      color === "rojo" ? `${w.horas_favorables.estricto[p.i][p.j]} h de riesgo · `
      : color === "amarillo" ? `${w.horas_favorables.margen[p.i][p.j]} h de posible riesgo · `
      : "";
    return (
      <>
        <strong style={{ color: COLOR[cat] }}>{TEXTO[cat]}</strong>
        <span>{horas}{f.miles(meta.dem[p.i][p.j])} m</span>
      </>
    );
  };

  return (
    <div className="mapa-rancha">
      <section className="map-panel" ref={panelRef}>
        <div className="map-heading">
          <div>
            <p className="eyebrow">RANCHA · 3 KM</p>
            <h1>Riesgo de rancha en el valle</h1>
          </div>
        </div>

        <div className="ventana-elegir" role="group" aria-label="Periodo">
          {VENTANAS.map((x) => (
            <button key={x.v} className={ventana === x.v ? "active" : ""} aria-pressed={ventana === x.v}
              onClick={() => setVentana(x.v)}>
              Próximas {x.texto}
            </button>
          ))}
        </div>

        <ul className="leyenda-rancha" aria-label="Leyenda">
          {CATEGORIAS.map((x) => (
            <li key={x.c}><span className="cuadro" style={{ background: x.color }} />{x.texto}</li>
          ))}
        </ul>

        <HeatMap
          meta={meta}
          colores={colores}
          etiqueta={`Mapa del riesgo de rancha en las próximas ${ventana === "24h" ? 24 : 48} horas`}
          sel={sel}
          onSelect={tocarPixel}
          tooltip={tooltip}
          superpuesto={pueblos.map((z) => {
            const es = z.nombre === seleccionado;
            return (
              <button key={z.nombre} ref={es ? botonRef : undefined}
                className={`marca-pueblo${es ? " elegido" : ""}${z.p.j > COLS * 0.65 ? " tip-izq" : ""}`}
                style={posicion(z.p)} onClick={() => elegir(z.nombre)} aria-pressed={es}
                aria-label={`${z.nombre}: ${TEXTO[z.cat]}`}>
                <span className="marca-punto" style={{ background: colorPueblo(z.cat) }} />
                {es ? (
                  <span ref={etiquetaRef} className={`marca-etiqueta${etiquetaIzq ? " izquierda" : ""}`}>{z.nombre}</span>
                ) : (
                  <span className="marca-tip" aria-hidden="true">{z.nombre}</span>
                )}
              </button>
            );
          })}
        />
        <p className="map-note">Toca un pueblo para ubicarlo en el mapa</p>
      </section>

      <section className="lista-pueblos" aria-label="Pueblos"
        style={altoMapa ? { maxHeight: altoMapa } : undefined}>
        <ul>
          {pueblos.map((z) => {
            const es = z.nombre === seleccionado;
            return (
              <li key={z.nombre}>
                <button className={es ? "elegido" : ""} aria-pressed={es} onClick={() => elegir(z.nombre)}
                  aria-label={`${z.nombre}: ${TEXTO[z.cat]}`} title={z.nombre}>
                  <span className="marca-punto" style={{ background: colorPueblo(z.cat) }} aria-hidden="true" />
                  <span className="lista-nombre">{z.nombre}</span>
                </button>
              </li>
            );
          })}
        </ul>
      </section>

      <footer className="alerta-pie">
        <p>{mapa.limitaciones}</p>
        <p>Horas de riesgo según la regla CARAH (humedad &gt; {mapa.umbral_hr.estricto}&nbsp;%; con margen &gt; {mapa.umbral_hr.margen}&nbsp;%).</p>
      </footer>
    </div>
  );
}
