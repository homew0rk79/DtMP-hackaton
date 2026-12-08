import { useLayoutEffect, useMemo, useRef, useState, type MouseEvent, type ReactNode } from "react";
import type { Campo, Meta, VarKey } from "../api";
import * as f from "../formato";

export const FILAS = 70; // latitudes (fila 0 = sur)
export const COLS = 35; // longitudes (columna 0 = oeste)

export interface Pixel { i: number; j: number }

const SEPARACION = 8; // px entre el anillo del píxel y su recuadro (mapa de categorías) // i = fila (0 = sur), j = columna (0 = oeste)

/** Posición CSS (en %) del centro de un píxel dentro del mapa. La fila 0 (sur) va abajo. */
export function posicion(p: Pixel) {
  return { left: `${((p.j + 0.5) / COLS) * 100}%`, top: `${((FILAS - 1 - p.i + 0.5) / FILAS) * 100}%` };
}

interface Base {
  meta: Meta;
  sel: Pixel | null;
  onSelect: (p: Pixel) => void;
}

/** Variable continua con su escala de color y leyenda en degradado (Vista técnica). */
interface Continuo extends Base {
  campo: Campo;
  variable: VarKey;
}

/** Colores fijos por celda (p. ej. categorías de riesgo). La leyenda la pone quien lo usa. */
interface Categorias extends Base {
  colores: string[][]; // 70 x 35, fila 0 = sur
  etiqueta: string; // texto accesible del mapa
  tooltip?: (p: Pixel) => ReactNode; // contenido del recuadro del píxel elegido
  superpuesto?: ReactNode; // elementos HTML encima del mapa (usar posicion())
}

// ---------------------------------------------------------------------------
// Mapa 70 x 35
// ---------------------------------------------------------------------------
export default function HeatMap(props: Continuo | Categorias) {
  const { meta, sel, onSelect } = props;
  const cat = "colores" in props ? props : null;
  const con = "campo" in props ? props : null;
  const escala = con ? f.ESCALAS[con.variable] : null;
  const campo = con?.campo;
  const colores = cat?.colores;

  // Se invierte el eje Y del SVG para que la fila 0 quede abajo (sur) y la fila 69 arriba (norte)
  const celdas = useMemo(() => {
    const out = [];
    for (let i = 0; i < FILAS; i++) {
      for (let j = 0; j < COLS; j++) {
        const fill = colores ? colores[i]?.[j] ?? f.SIN_DATO : f.colorDe(campo!.z[i]?.[j] ?? null, escala!);
        out.push(
          <rect key={i * COLS + j} x={j} y={FILAS - 1 - i} width="1.04" height="1.04" fill={fill} />,
        );
      }
    }
    return out;
  }, [campo, escala, colores]);

  // Mapa de categorías: el recuadro del píxel va arriba a la derecha del anillo; si se saldría
  // del mapa por un borde, pasa al otro lado (se mide su tamaño real).
  const tipRef = useRef<HTMLDivElement>(null);
  const [lado, setLado] = useState({ izq: false, abajo: false });
  const esCat = cat !== null;
  useLayoutEffect(() => {
    const tip = tipRef.current;
    const caja = tip?.parentElement;
    if (!esCat || !sel || !tip || !caja) return;
    const x = ((sel.j + 0.5) / COLS) * caja.clientWidth;
    const y = ((FILAS - 1 - sel.i + 0.5) / FILAS) * caja.clientHeight;
    const izq = x + SEPARACION + tip.offsetWidth > caja.clientWidth;
    const abajo = y - SEPARACION - tip.offsetHeight < 0;
    setLado((l) => (l.izq === izq && l.abajo === abajo ? l : { izq, abajo }));
  }, [esCat, sel, colores]);

  const latTicks = f.linspace(meta.lats[FILAS - 1], meta.lats[0], 4); // de norte a sur
  const lonTicks = f.linspace(meta.lons[0], meta.lons[COLS - 1], 3);

  function click(e: MouseEvent<SVGSVGElement>) {
    const r = e.currentTarget.getBoundingClientRect();
    const j = Math.min(COLS - 1, Math.max(0, Math.floor(((e.clientX - r.left) / r.width) * COLS)));
    const filaSvg = Math.min(FILAS - 1, Math.max(0, Math.floor(((e.clientY - r.top) / r.height) * FILAS)));
    onSelect({ i: FILAS - 1 - filaSvg, j });
  }

  let tooltip: ReactNode = null;
  if (sel && con) {
    const valorSel = con.campo.z[sel.i]?.[sel.j] ?? null;
    tooltip = (
      <>
        <strong>{f.num(valorSel, 1)} {con.campo.unidad}</strong>
        <span>{f.miles(meta.dem[sel.i][sel.j])} m</span>
      </>
    );
  } else if (sel && cat?.tooltip) {
    tooltip = cat.tooltip(sel);
  }

  return (
    <div className={cat ? "map-layout sin-leyenda" : "map-layout"}>
      <div className="lat-axis" aria-hidden="true">
        {latTicks.map((v) => <span key={v}>{f.num(v, 1)}°</span>)}
      </div>
      <div className="map-wrap">
        <div className="heatmap-box">
          <svg className="heatmap" viewBox={`0 0 ${COLS} ${FILAS}`} preserveAspectRatio="none"
            role="img" aria-label={cat ? cat.etiqueta : "Mapa del pronóstico a 3 km"} onClick={click}>
            <rect width={COLS} height={FILAS} fill={f.SIN_DATO} />
            <g>{celdas}</g>
            <g className="grid-lines" stroke="rgba(255,255,255,.14)" strokeWidth=".1">
              <path d="M0 17.5h35M0 35h35M0 52.5h35M8.75 0v70M17.5 0v70M26.25 0v70" />
            </g>
            {sel && cat && (
              // Anillo discreto, del tamaño de un píxel: no debe parecer un pueblo seleccionado
              <circle cx={sel.j + 0.5} cy={FILAS - 1 - sel.i + 0.5} r=".8" className="map-marker"
                fill="none" stroke="rgba(255,255,255,.7)" strokeWidth="1.5" vectorEffect="non-scaling-stroke" />
            )}
            {sel && !cat && (
              <g transform={`translate(${sel.j + 0.5} ${FILAS - 1 - sel.i + 0.5})`} className="map-marker">
                <circle r="1.75" fill="#0E1116" stroke="#E6EDF3" strokeWidth=".45" />
                <circle r=".58" fill="#4AA3FF" />
              </g>
            )}
          </svg>
          {cat?.superpuesto}
          {sel && tooltip && cat && (
            <div ref={tipRef} className="map-tooltip discreto" style={{
              ...posicion(sel),
              transform: `translate(${lado.izq ? `calc(-100% - ${SEPARACION}px)` : `${SEPARACION}px`}, ${
                lado.abajo ? `${SEPARACION}px` : `calc(-100% - ${SEPARACION}px)`})`,
            }}>
              {tooltip}
            </div>
          )}
          {sel && tooltip && !cat && (
            <div className="map-tooltip" style={{
              ...posicion(sel),
              transform: `translate(${sel.j > COLS * 0.6 ? "calc(-100% - 12px)" : "12px"}, ${sel.i > FILAS * 0.9 ? "10%" : "-110%"})`,
            }}>
              {tooltip}
            </div>
          )}
        </div>
        <div className="lon-axis" aria-hidden="true">
          {lonTicks.map((v) => <span key={v}>{f.num(v, 2)}°</span>)}
        </div>
      </div>
      {con && escala && (
        <div className="legend" aria-label="Escala de colores">
          <span className="legend-unit">{con.campo.unidad}</span>
          <div className="legend-content">
            <div className="legend-bar" style={{ background: f.degradado(escala) }} />
            <div className="legend-values">
              {f.linspace(escala.max, escala.min, 5).map((v) => <span key={v}>{f.num(v, 0)}</span>)}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
