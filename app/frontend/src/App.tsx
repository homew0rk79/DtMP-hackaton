// Contenedor de la app: barra superior, avisos comunes y navegación por el hash de la URL.
//   #alerta (o cualquier otro valor) -> Mi alerta (por defecto)
//   #mapa                            -> Mapa del valle
//   #tecnico                         -> Vista técnica (legacy; no tiene botón)
// Funciona junto con ?demo: /?demo#mapa abre el mapa con datos sintéticos.
import { useCallback, useEffect, useState, type ReactNode } from "react";
import { api, DEMO, type Estado } from "./api";
import * as f from "./formato";
import MapaRancha from "./pantallas/MapaRancha";
import MiAlerta, { guardarZona, leerZonaGuardada } from "./pantallas/MiAlerta";
import VistaTecnica from "./pantallas/VistaTecnica";

type Pestana = "alerta" | "mapa" | "tecnico";

function leerHash(): Pestana {
  const h = window.location.hash;
  if (h === "#mapa") return "mapa";
  if (h === "#tecnico") return "tecnico";
  return "alerta";
}

/** Los botones solo cambian el hash; el listener de "hashchange" cambia la pantalla. */
function irA(p: Pestana) {
  window.location.hash = p;
}

// ---------------------------------------------------------------------------
// Íconos
// ---------------------------------------------------------------------------
function MountainMark() {
  return (
    <svg viewBox="0 0 28 28" aria-hidden="true">
      <path d="M3 22 11.2 7l3.2 5.6L17.2 9 25 22H3Z" />
      <path d="m8.7 11.7 2.5 2 2-1.7m1.2.6 2 2 2.2-2.4" />
    </svg>
  );
}

function IconoAlerta() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <rect x="7" y="2.5" width="10" height="19" rx="3" />
      <circle cx="12" cy="7" r="1.6" />
      <circle cx="12" cy="12" r="1.6" />
      <circle cx="12" cy="17" r="1.6" />
    </svg>
  );
}

function IconoMapa() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d="M3 6.5 9 4l6 2.5L21 4v13.5L15 20l-6-2.5L3 20V6.5Z" />
      <path d="M9 4v13.5M15 6.5V20" />
    </svg>
  );
}

const BOTONES: { p: Pestana; texto: string; icono: ReactNode }[] = [
  { p: "alerta", texto: "Mi alerta", icono: <IconoAlerta /> },
  { p: "mapa", texto: "Mapa", icono: <IconoMapa /> },
];

// ---------------------------------------------------------------------------
// App
// ---------------------------------------------------------------------------
export default function App() {
  const [pestana, setPestana] = useState<Pestana>(leerHash);
  const [estado, setEstado] = useState<Estado | null>(null);
  const [errorGeneral, setErrorGeneral] = useState<string | null>(null);
  const [intento, setIntento] = useState(0); // cambia con "Reintentar" para volver a pedir los datos
  // Pueblo elegido: se comparte entre Mi alerta y el Mapa, y se recuerda en el celular
  const [zona, setZona] = useState<string | null>(leerZonaGuardada);

  // Navegación: atrás/adelante del navegador, enlaces y botones cambian el hash
  useEffect(() => {
    const alCambiar = () => setPestana(leerHash());
    window.addEventListener("hashchange", alCambiar);
    return () => window.removeEventListener("hashchange", alCambiar);
  }, []);

  // ¿Hay predicciones? (común a todas las pantallas). Se repite con cada "Reintentar".
  useEffect(() => {
    let vigente = true;
    api.estado()
      .then((e) => { if (vigente) setEstado(e); })
      .catch((err) => { if (vigente) setErrorGeneral(err instanceof Error ? err.message : String(err)); });
    return () => { vigente = false; };
  }, [intento]);

  // El usuario ve un mensaje simple; el detalle técnico queda en la consola para el equipo
  useEffect(() => {
    if (errorGeneral) console.error("Error al cargar el pronóstico:", errorGeneral);
  }, [errorGeneral]);

  const avisarError = useCallback((mensaje: string) => setErrorGeneral(mensaje), []);

  /** Vuelve a pedir los datos sin recargar la página: la pantalla activa se vuelve a montar y recarga lo suyo. */
  function reintentar() {
    setErrorGeneral(null);
    setEstado(null);
    setIntento((n) => n + 1);
  }
  const listo = !errorGeneral && estado?.hay_prediccion;

  function elegirZona(nombre: string) {
    setZona(nombre);
    guardarZona(nombre);
  }

  /** Desde el mapa: elegir el pueblo y abrir Mi alerta. */
  function abrirZona(nombre: string) {
    elegirZona(nombre);
    irA("alerta");
  }

  return (
    <main className="app-shell">
      <header className="topbar">
        <a className="brand" href="#" aria-label="Inicio">
          <span className="brand-mark"><MountainMark /></span>
          <span>Pronóstico 3 km <i>·</i> Cordillera Blanca</span>
        </a>
        <div className="status">
          {DEMO && <span className="demo-tag">Datos sintéticos</span>}
          <span className={`status-dot ${estado?.hay_prediccion ? "" : "off"}`} />
          <span className="status-texto">
            {estado?.hay_prediccion && estado.actualizado
              ? <>Actualizado {f.actualizado(estado.actualizado)} <i>·</i> {estado.n_horas} horas</>
              : errorGeneral ? "Sin conexión" : estado ? "Sin predicciones" : "Conectando…"}
          </span>
        </div>
      </header>

      <div className="content">
        {pestana !== "tecnico" && (
          <nav className="tabs" aria-label="Pantallas">
            {BOTONES.map((b) => (
              <button key={b.p} className={pestana === b.p ? "active" : ""}
                aria-current={pestana === b.p ? "page" : undefined} onClick={() => irA(b.p)}>
                {b.icono}<span>{b.texto}</span>
              </button>
            ))}
          </nav>
        )}

        {errorGeneral || (estado && !estado.hay_prediccion) ? (
          <section className="notice">
            <p className="eyebrow">{errorGeneral ? "ERROR" : "SIN DATOS"}</p>
            {errorGeneral ? (
              <>
                <h2>No pudimos cargar el pronóstico</h2>
                <p>Revisa tu conexión e inténtalo de nuevo.</p>
                <button className="boton-reintentar" onClick={reintentar}>Reintentar</button>
              </>
            ) : (
              <>
                <h2>Aún no hay predicciones</h2>
                <p>Genera <code>app/salidas/prediccion.npz</code> con <code>python app/ejemplo_producto.py</code> y recarga la página.</p>
              </>
            )}
          </section>
        ) : !listo ? (
          <p className="panel-msg">Conectando…</p>
        ) : pestana === "tecnico" ? (
          <VistaTecnica onError={avisarError} />
        ) : pestana === "mapa" ? (
          <MapaRancha onAbrirZona={abrirZona} />
        ) : (
          <MiAlerta estado={estado} zona={zona} onZona={elegirZona} />
        )}
      </div>
    </main>
  );
}
