// Mi alerta: semáforo de rancha (regla CARAH) para el pueblo elegido. Pantalla por defecto.
// No usa ni pide la ubicación del usuario: el pueblo se elige de una lista.
import { useEffect, useState } from "react";
import { api, type ColorRancha, type Estado, type Rancha, type Zona } from "../api";
import * as f from "../formato";

const CLAVE_ZONA = "rancha.zona";

export function leerZonaGuardada(): string | null {
  try {
    return window.localStorage.getItem(CLAVE_ZONA);
  } catch {
    return null;
  }
}

export function guardarZona(nombre: string) {
  try {
    window.localStorage.setItem(CLAVE_ZONA, nombre);
  } catch {
    /* sin almacenamiento: la elección dura solo esta visita */
  }
}

// ---------------------------------------------------------------------------
// Textos e íconos
// ---------------------------------------------------------------------------
const TITULO: Record<ColorRancha, string> = {
  rojo: "Riesgo",
  amarillo: "Cuidado",
  verde: "Sin riesgo",
};

/** Ícono del motivo cuando no hay riesgo. La API manda el texto (MOTIVOS en main.py). */
function IconoMotivo({ motivo }: { motivo: string }) {
  const m = motivo.toLowerCase();
  if (m.includes("frío")) {
    return (
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <path d="M12 2v20M3.3 7l17.4 10M3.3 17 20.7 7M9 4l3 2 3-2M9 20l3-2 3 2" />
      </svg>
    );
  }
  if (m.includes("calor")) {
    return (
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <circle cx="12" cy="12" r="4.5" />
        <path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8" />
      </svg>
    );
  }
  if (m.includes("seco")) {
    return (
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <path d="M12 3s6 6.6 6 11a6 6 0 0 1-12 0c0-4.4 6-11 6-11Z" />
        <path d="M4 4l16 16" />
      </svg>
    );
  }
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <circle cx="12" cy="12" r="9" />
      <path d="M12 7v5l3 2" />
    </svg>
  );
}

function Semaforo({ color }: { color: ColorRancha }) {
  return (
    <div className="luces" aria-hidden="true">
      {(["rojo", "amarillo", "verde"] as const).map((c) => (
        <span key={c} className={`luz ${c} ${c === color ? "encendida" : ""}`} />
      ))}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Pantalla
// ---------------------------------------------------------------------------
export default function MiAlerta({
  estado, zona, onZona,
}: {
  estado: Estado | null;
  zona: string | null;
  onZona: (nombre: string) => void;
}) {
  const [zonas, setZonas] = useState<Zona[] | null>(null);
  const [errorZonas, setErrorZonas] = useState<string | null>(null);
  const [alerta, setAlerta] = useState<Rancha | null>(null);
  const [errorAlerta, setErrorAlerta] = useState<string | null>(null);

  // Lista de pueblos
  useEffect(() => {
    const ctrl = new AbortController();
    api.zonas(ctrl.signal)
      .then(setZonas)
      .catch((err) => { if (err.name !== "AbortError") setErrorZonas(err.message); });
    return () => ctrl.abort();
  }, []);

  // Si el pueblo guardado ya no existe en la lista, se pide elegir de nuevo
  const zonaValida = zonas && zona && zonas.some((z) => z.nombre === zona) ? zona : null;

  // Alerta del pueblo elegido
  useEffect(() => {
    setAlerta(null);
    setErrorAlerta(null);
    if (!zonaValida) return;
    const ctrl = new AbortController();
    api.rancha(zonaValida, ctrl.signal)
      .then(setAlerta)
      .catch((err) => { if (err.name !== "AbortError") setErrorAlerta(err.message); });
    return () => ctrl.abort();
  }, [zonaValida]);

  return (
    <div className="alerta">
      <label className="zona-elegir">
        <span>Elige tu pueblo</span>
        <select value={zonaValida ?? ""} disabled={!zonas} onChange={(e) => e.target.value && onZona(e.target.value)}>
          <option value="" disabled>{zonas ? "Elige tu pueblo" : "Cargando…"}</option>
          {zonas?.map((z) => <option key={z.nombre} value={z.nombre}>{z.nombre}</option>)}
        </select>
      </label>

      {errorZonas ? (
        <p className="alerta-msg">No se pudo cargar la lista de pueblos: {errorZonas}</p>
      ) : !zonas ? null : !zonaValida ? (
        <p className="alerta-msg grande">Elige tu pueblo para ver la alerta de rancha.</p>
      ) : errorAlerta ? (
        <p className="alerta-msg">No se pudo calcular la alerta: {errorAlerta}</p>
      ) : !alerta ? (
        <p className="alerta-msg">Cargando…</p>
      ) : (
        <TarjetaAlerta alerta={alerta} />
      )}

      <footer className="alerta-pie">
        <p>{alerta?.limitaciones ?? "No predice lluvia ni mojado de hoja. La regla CARAH no está validada en Áncash. No es un diagnóstico."}</p>
        {estado?.actualizado && <p>Actualizado {f.actualizado(estado.actualizado)}</p>}
      </footer>
      {alerta && <Detalles alerta={alerta} />}
    </div>
  );
}

/** Desplegable con las horas por umbral y el rango de humedad y temperatura. Cerrado por defecto. */
function Detalles({ alerta }: { alerta: Rancha }) {
  const d = alerta.detalle;
  const h = alerta.horas_favorables;
  const rango = ([min, max]: [number, number], unidad: string) =>
    `${Math.round(min)} a ${Math.round(max)} ${unidad}`;

  return (
    <details className="detalles">
      <summary>Ver detalles</summary>
      <table>
        <thead>
          <tr>
            <th />
            <th>Próx. 24 h</th>
            <th>Próx. 48 h</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <th scope="row">Horas con humedad &gt; {alerta.umbral_hr.estricto} %</th>
            <td>{h.estricto["24h"]} h</td>
            <td>{h.estricto["48h"]} h</td>
          </tr>
          <tr>
            <th scope="row">Horas con humedad &gt; {alerta.umbral_hr.margen} % (margen)</th>
            <td>{h.margen["24h"]} h</td>
            <td>{h.margen["48h"]} h</td>
          </tr>
          {d && (
            <>
              <tr>
                <th scope="row">Humedad</th>
                <td>{rango(d["24h"].hr, "%")}</td>
                <td>{rango(d["48h"].hr, "%")}</td>
              </tr>
              <tr>
                <th scope="row">Temperatura</th>
                <td>{rango(d["24h"].t, "°C")}</td>
                <td>{rango(d["48h"].t, "°C")}</td>
              </tr>
            </>
          )}
        </tbody>
      </table>
      <p>
        La rancha necesita humedad sobre {alerta.umbral_hr.estricto} % durante varias horas seguidas y una
        temperatura media entre 7 y 27 °C.
      </p>
    </details>
  );
}

function TarjetaAlerta({ alerta }: { alerta: Rancha }) {
  const h = alerta.horas_favorables;
  // En amarillo el riesgo viene solo del umbral con margen: se cuentan esas horas
  const amarillo = alerta.color === "amarillo";
  const horasDe = amarillo ? h.margen : h.estricto;
  const etiqueta = amarillo ? "de posible riesgo" : "de riesgo";
  const claseRiesgo = amarillo ? "con-posible-riesgo" : alerta.color === "rojo" ? "con-riesgo" : "";
  const ventanas = [
    { clave: "24h" as const, texto: "Próximas 24 horas", horas: 24 },
    { clave: "48h" as const, texto: "Próximas 48 horas", horas: 48 },
  ];

  return (
    <>
      <section className={`semaforo ${alerta.color}`}
        aria-label={`${TITULO[alerta.color]}. ${alerta.mensaje}${alerta.motivo ? " " + alerta.motivo : ""}`}>
        <Semaforo color={alerta.color} />
        <div className="semaforo-texto">
          <p className="zona-nombre">{alerta.zona} <span>· {f.miles(alerta.altitud_m)} m</span></p>
          <h1>{TITULO[alerta.color]}</h1>
          <p className="mensaje">{alerta.mensaje}</p>
          {alerta.motivo && (
            <p className="motivo"><IconoMotivo motivo={alerta.motivo} />{alerta.motivo}</p>
          )}
          {alerta.inicio_lima && (
            <p className="inicio">{f.inicioRelativo(alerta.inicio_lima)}</p>
          )}
        </div>
      </section>

      <section className="horas-grid" aria-label="Horas favorables a la rancha">
        {ventanas.map((v) => {
          const horas = horasDe[v.clave];
          return (
            <article key={v.clave} className={`hora-card ${horas > 0 ? claseRiesgo : ""}`}>
              <p>{v.texto}</p>
              <strong>{horas} h</strong>
              <span className="de-riesgo">{etiqueta}</span>
              {v.horas === 48 && alerta.horas_analizadas < 48 && (
                <span className="margen">Solo hay {alerta.horas_analizadas} h de pronóstico</span>
              )}
            </article>
          );
        })}
      </section>
    </>
  );
}
