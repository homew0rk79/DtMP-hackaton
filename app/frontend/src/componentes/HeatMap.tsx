import { useMemo, type MouseEvent } from "react";
import type { Campo, Meta, VarKey } from "../api";
import * as f from "../formato";

export const FILAS = 70; // latitudes (fila 0 = sur)
export const COLS = 35; // longitudes (columna 0 = oeste)

export interface Pixel { i: number; j: number } // i = fila (0 = sur), j = columna (0 = oeste)

// ---------------------------------------------------------------------------
// Mapa 70 x 35
// ---------------------------------------------------------------------------
export default function HeatMap({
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
