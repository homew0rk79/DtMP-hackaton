// Mapa del valle con el riesgo de rancha (regla CARAH) por píxel de 3 km, de /api/rancha/mapa.
// Los pueblos van marcados con su color; al tocar uno se abre "Mi alerta" con ese pueblo.
// En los datos la fila 0 es el SUR: HeatMap y posicion() ya invierten el eje (y SVG = 69 − i).
import { useEffect, useMemo, useState } from "react";
import {
  api, type CausaRancha, type ColorRancha, type MapaRancha as MapaRanchaDatos, type Meta, type VentanaRancha, type Zona,
} from "../api";
import HeatMap, { COLS, posicion, type Pixel } from "../componentes/HeatMap";
import * as f from "../formato";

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

const MOTIVO_CORTO: Record<CausaRancha, string> = {
  frio: "frío",
  calor: "calor",
  seco: "aire seco",
  corto: "humedad corta",
};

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

export default function MapaRancha({ onAbrirZona }: { onAbrirZona: (nombre: string) => void }) {
  const [meta, setMeta] = useState<Meta | null>(null);
  const [mapa, setMapa] = useState<MapaRanchaDatos | null>(null);
  const [zonas, setZonas] = useState<Zona[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [ventana, setVentana] = useState<VentanaRancha>("48h"); // el semáforo de Mi alerta usa 48 h
  const [sel, setSel] = useState<Pixel | null>(null);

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

  // Pueblos en su píxel, con la categoría de la ventana elegida
  const pueblos = useMemo(() => {
    if (!meta || !w) return [];
    return zonas.map((z) => {
      const p = pixelMasCercano(meta, z.lat, z.lon);
      return {
        ...z, p,
        cat: categoria(w.color[p.i][p.j], w.causa[p.i][p.j]),
        causa: w.causa[p.i][p.j],
        estricto: w.horas_favorables.estricto[p.i][p.j],
        margen: w.horas_favorables.margen[p.i][p.j],
      };
    });
  }, [meta, w, zonas]);

  if (error) return <p className="alerta-msg">No se pudo cargar el mapa de rancha: {error}</p>;
  if (!meta || !mapa || !w || !colores) return <p className="alerta-msg">Cargando mapa…</p>;

  const tooltip = (p: Pixel) => {
    const cat = categoria(w.color[p.i][p.j], w.causa[p.i][p.j]);
    return (
      <>
        <strong style={{ color: COLOR[cat] }}>{TEXTO[cat]}</strong>
        <span>{w.horas_favorables.estricto[p.i][p.j]} h · {f.miles(meta.dem[p.i][p.j])} m</span>
      </>
    );
  };

  return (
    <div className="mapa-rancha">
      <section className="map-panel">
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
          onSelect={setSel}
          tooltip={tooltip}
          superpuesto={pueblos.map((z) => (
            <button key={z.nombre} className={`pueblo ${z.p.j > COLS * 0.65 ? "izquierda" : ""}`}
              style={posicion(z.p)} onClick={() => onAbrirZona(z.nombre)}
              aria-label={`${z.nombre}: ${TEXTO[z.cat]}. Abrir mi alerta`}>
              <span className="pueblo-punto" style={{ background: COLOR[z.cat] }} />
              <span className="pueblo-nombre">{z.nombre}</span>
            </button>
          ))}
        />
        <p className="map-note">Toca un pueblo para ver su alerta</p>
      </section>

      <section className="comparar" aria-label="Comparar pueblos">
        <h2>Pueblos · próximas {ventana === "24h" ? 24 : 48} horas</h2>
        <ul>
          {pueblos.map((z) => (
            <li key={z.nombre}>
              <button onClick={() => onAbrirZona(z.nombre)}>
                <span className="pueblo-punto" style={{ background: COLOR[z.cat] }} />
                <span className="comparar-nombre">
                  {z.nombre}
                  <small>{f.miles(z.altitud_m)} m</small>
                </span>
                <span className="comparar-dato">
                  <strong>{z.estricto} h</strong>
                  <small>
                    {z.estricto > 0 || z.margen > 0
                      ? `con margen: ${z.margen} h`
                      : z.causa ? MOTIVO_CORTO[z.causa] : ""}
                  </small>
                </span>
              </button>
            </li>
          ))}
        </ul>
      </section>

      <footer className="alerta-pie">
        <p>{mapa.limitaciones}</p>
        <p>Horas de riesgo según la regla CARAH (humedad &gt; {mapa.umbral_hr.estricto}&nbsp;%; con margen &gt; {mapa.umbral_hr.margen}&nbsp;%).</p>
      </footer>
    </div>
  );
}
