// Datos sintéticos para probar la interfaz sin la API: se activan con ?demo en la URL.
// NO son pronósticos reales. Imitan el formato de app/api/main.py.
import type {
  CausaRancha, ColorRancha, Estado, MapaRancha, Meta, Rancha, VentanaMapaRancha, VentanaRancha, Zona,
} from "./api";

const pausa = <T>(v: T, ms = 150) => new Promise<T>((ok) => setTimeout(() => ok(v), ms));

const p2 = (n: number) => String(n).padStart(2, "0");

// Horas en hora de Lima (UTC−5, sin horario de verano), como la API, sin importar la zona
// horaria del navegador: se desplaza el instante 5 h y se leen los campos UTC.
const LIMA_MS = -5 * 3600_000;

/** Hora de Lima dentro de n horas (se leen sus campos con getUTC*). */
const lima = (n = 0) => new Date(Date.now() + LIMA_MS + n * 3600_000);

const fecha = (d: Date) => `${d.getUTCFullYear()}-${p2(d.getUTCMonth() + 1)}-${p2(d.getUTCDate())}`;

/** Ahora en Lima como "YYYY-MM-DD HH:MM". */
function ahoraTexto(): string {
  const d = lima();
  return `${fecha(d)} ${p2(d.getUTCHours())}:${p2(d.getUTCMinutes())}`;
}

/** Hora en punto de Lima dentro de n horas, como la API: "YYYY-MM-DD HH:00". */
function enHoras(n: number): string {
  const d = lima(n);
  return `${fecha(d)} ${p2(d.getUTCHours())}:00`;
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
  hr: [[number, number], [number, number]]; // rango de humedad (%) en 24 h y 48 h
  t: [[number, number], [number, number]];  // rango de temperatura (°C) en 24 h y 48 h
}> = {
  Caraz: {
    color: "rojo", causa: null, inicio: 5, estricto: [12, 26], margen: [15, 31],
    hr: [[71, 98], [66, 98]], t: [[9.4, 19.8], [8.7, 20.5]],
  },
  Carhuaz: {
    color: "amarillo", causa: null, inicio: 30, estricto: [0, 0], margen: [0, 16],
    hr: [[55, 83], [55, 89]], t: [[7.9, 17.2], [7.5, 18.1]],
  },
  Catac: {
    color: "verde", causa: "seco", inicio: null, estricto: [0, 0], margen: [0, 0],
    hr: [[34, 76], [31, 79]], t: [[2.8, 15.1], [2.1, 15.6]],
  },
  Conococha: {
    color: "verde", causa: "frio", inicio: null, estricto: [0, 0], margen: [0, 0],
    hr: [[68, 96], [65, 97]], t: [[-3.2, 6.4], [-4.0, 6.9]],
  },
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
    detalle: { "24h": { hr: c.hr[0], t: c.t[0] }, "48h": { hr: c.hr[1], t: c.t[1] } },
    limitaciones: LIMITACIONES,
  });
}

// ---------------------------------------------------------------------------
// Grilla 70 x 35 sintética (fila 0 = sur). Mismos límites que data/static.npz.
// ---------------------------------------------------------------------------
const FILAS = 70;
const COLS = 35;
const linspace = (a: number, b: number, n: number) => Array.from({ length: n }, (_, k) => a + ((b - a) * k) / (n - 1));
const LATS = linspace(-10.2642, -8.4031, FILAS);
const LONS = linspace(-78.033, -77.1036, COLS);
const masCercano = (arr: number[], v: number) =>
  arr.reduce((best, x, k) => (Math.abs(x - v) < Math.abs(arr[best] - v) ? k : best), 0);

// Relieve inventado: un valle que pasa por los cuatro pueblos, la "Cordillera Blanca" al este
// y la "Cordillera Negra" al oeste; el valle sube hacia el sur.
const ejeValle = (i: number) => 30.5 - 0.5 * i; // columna del fondo del valle en la fila i
const DEM: number[][] = Array.from({ length: FILAS }, (_, i) =>
  Array.from({ length: COLS }, (_, j) => {
    const d = j - ejeValle(i);
    const alt = 2000 + (60 - i) * 30 + 2700 * Math.exp(-(((d - 7) / 3.5) ** 2)) + 1700 * Math.exp(-(((d + 9) / 4) ** 2))
      + 80 * Math.abs(d);
    return Math.round(Math.max(800, alt));
  }));

function meta(): Promise<Meta> {
  return pausa<Meta>({
    lats: LATS,
    lons: LONS,
    horas_utc: [],
    horas_lima: [],
    variables: {} as Meta["variables"],
    dem: DEM,
  });
}

/** Semáforo inventado a partir del relieve; los píxeles de los pueblos coinciden con CASOS. */
function ranchaMapa(): Promise<MapaRancha> {
  const ventana = (v: VentanaRancha): VentanaMapaRancha => {
    const matriz = <T>(fn: (i: number, j: number) => T) =>
      Array.from({ length: FILAS }, (_, i) => Array.from({ length: COLS }, (_, j) => fn(i, j)));
    const es48 = v === "48h";
    const celda = matriz((i, j): { color: ColorRancha; causa: CausaRancha | null; e: number; m: number } => {
      const alt = DEM[i][j];
      const d = Math.abs(j - ejeValle(i));
      if (alt > 3900) return { color: "verde", causa: "frio", e: 0, m: 0 };
      if (alt > 3400) return { color: "verde", causa: "seco", e: 0, m: 0 };
      if (d < 2.5 && i > (es48 ? 40 : 44)) return { color: "rojo", causa: null, e: es48 ? 26 : 12, m: es48 ? 31 : 15 };
      if (d < (es48 ? 4.5 : 3) && i > 24) return { color: "amarillo", causa: "corto", e: 0, m: es48 ? 16 : 11 };
      return { color: "verde", causa: "corto", e: 0, m: 0 };
    });
    // Los pueblos: igual que mock.rancha (que usa 48 h para el semáforo)
    for (const z of ZONAS) {
      const c = CASOS[z.nombre];
      const i = masCercano(LATS, z.lat);
      const j = masCercano(LONS, z.lon);
      const k = es48 ? 1 : 0;
      const riesgoE = c.estricto[k] > 0;
      const riesgoM = c.margen[k] > 0;
      celda[i][j] = {
        color: riesgoE ? "rojo" : riesgoM ? "amarillo" : "verde",
        causa: riesgoE ? null : c.causa ?? "corto",
        e: c.estricto[k],
        m: c.margen[k],
      };
    }
    return {
      color: celda.map((f) => f.map((x) => x.color)),
      causa: celda.map((f) => f.map((x) => x.causa)),
      horas_favorables: {
        estricto: celda.map((f) => f.map((x) => x.e)),
        margen: celda.map((f) => f.map((x) => x.m)),
      },
    };
  };
  return pausa<MapaRancha>({
    desde_lima: enHoras(0),
    hasta_lima: enHoras(47),
    horas_analizadas: 48,
    umbral_hr: { estricto: 90, margen: 85 },
    ventanas: { "24h": ventana("24h"), "48h": ventana("48h") },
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
  meta,
  ranchaMapa,
};
