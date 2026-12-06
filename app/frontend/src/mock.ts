// Datos sintéticos para probar la interfaz sin la API: se activan con ?demo en la URL.
// NO son pronósticos reales. Imitan el formato de app/api/main.py.
import type { ColorRancha, Estado, Rancha, Zona } from "./api";

const pausa = <T>(v: T, ms = 150) => new Promise<T>((ok) => setTimeout(() => ok(v), ms));

const p2 = (n: number) => String(n).padStart(2, "0");

/** Fecha local como "YYYY-MM-DD HH:MM". */
function ahoraTexto(): string {
  const d = new Date();
  return `${d.getFullYear()}-${p2(d.getMonth() + 1)}-${p2(d.getDate())} ${p2(d.getHours())}:${p2(d.getMinutes())}`;
}

/** Hora en punto dentro de n horas, como la API: "YYYY-MM-DD HH:00". */
function enHoras(n: number): string {
  const d = new Date();
  d.setMinutes(0, 0, 0);
  d.setHours(d.getHours() + n);
  return `${d.getFullYear()}-${p2(d.getMonth() + 1)}-${p2(d.getDate())} ${p2(d.getHours())}:00`;
}

// Mismos textos que MENSAJES y MOTIVOS en app/api/main.py
const MENSAJES: Record<ColorRancha, string> = {
  rojo: "Riesgo de rancha. Revisa tu cultivo o considera una aplicación preventiva.",
  amarillo: "Posible riesgo de rancha. Vigila tu cultivo.",
  verde: "Sin riesgo de rancha.",
};
const MOTIVOS = {
  frio: "Hace mucho frío para la rancha.",
  calor: "Hace mucho calor para la rancha.",
  seco: "El aire está seco.",
  corto: "La humedad no dura lo suficiente.",
};
const LIMITACIONES =
  "No predice lluvia ni mojado de hoja. La regla CARAH no está validada en Áncash. No es un diagnóstico.";

// Las zonas reales de app/zonas.json, con altitudes aproximadas del modelo
const ZONAS: Zona[] = [
  { nombre: "Caraz", lat: -9.05, lon: -77.81, altitud_m: 2293 },
  { nombre: "Carhuaz", lat: -9.28, lon: -77.65, altitud_m: 2871 },
  { nombre: "Catac", lat: -9.8, lon: -77.43, altitud_m: 3644 },
  { nombre: "Conococha", lat: -10.12, lon: -77.28, altitud_m: 4033 },
];

// Un caso de cada tipo: rojo, amarillo, verde por sequedad y verde por frío
const CASOS: Record<string, {
  color: ColorRancha;
  causa: keyof typeof MOTIVOS | null;
  inicio: number | null; // horas desde ahora
  estricto: [number, number]; // horas favorables en 24 h y 48 h
  margen: [number, number];
}> = {
  Caraz: { color: "rojo", causa: null, inicio: 5, estricto: [12, 26], margen: [15, 31] },
  Carhuaz: { color: "amarillo", causa: null, inicio: 30, estricto: [0, 0], margen: [0, 16] },
  Catac: { color: "verde", causa: "seco", inicio: null, estricto: [0, 0], margen: [0, 0] },
  Conococha: { color: "verde", causa: "frio", inicio: null, estricto: [0, 0], margen: [0, 0] },
};

function rancha(nombre: string): Promise<Rancha> {
  const z = ZONAS.find((x) => x.nombre === nombre);
  const c = CASOS[nombre];
  if (!z || !c) return Promise.reject(new Error(`Zona '${nombre}' no existe. Consulta /api/zonas`));
  return pausa<Rancha>({
    zona: z.nombre,
    altitud_m: z.altitud_m,
    color: c.color,
    mensaje: MENSAJES[c.color],
    motivo: c.color === "verde" && c.causa ? MOTIVOS[c.causa] : null,
    inicio_lima: c.inicio === null ? null : enHoras(c.inicio),
    horas_favorables: {
      estricto: { "24h": c.estricto[0], "48h": c.estricto[1] },
      margen: { "24h": c.margen[0], "48h": c.margen[1] },
    },
    horas_analizadas: 48,
    umbral_hr: { estricto: 90, margen: 85 },
    limitaciones: LIMITACIONES,
  });
}

export const mock = {
  estado: () =>
    pausa<Estado>({
      hay_prediccion: true,
      actualizado: ahoraTexto(),
      n_horas: 50,
      desde_lima: null,
      hasta_lima: null,
    }),
  zonas: () => pausa<Zona[]>(ZONAS),
  rancha,
};
