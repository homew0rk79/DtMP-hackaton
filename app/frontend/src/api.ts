import { mock } from "./mock";

// Con ?demo en la URL se simulan (mock.ts) estado, meta, zonas, rancha y ranchaMapa.
// campo, serie y heladas siempre llaman a la API real (la Vista técnica no carga nada en demo).
export const DEMO = new URLSearchParams(location.search).has("demo");

export type VarKey = "T" | "RH" | "VEL" | "U" | "V";

export interface Estado {
  hay_prediccion: boolean;
  actualizado: string | null;
  n_horas: number;
  desde_lima: string | null;
  hasta_lima: string | null;
}

export interface Meta {
  lats: number[]; // 70, sur -> norte
  lons: number[]; // 35, oeste -> este
  horas_utc: string[];
  horas_lima: string[]; // "YYYY-MM-DD HH:00"
  variables: Record<VarKey, { unidad: string; nombre: string }>;
  dem: number[][]; // 70 x 35, fila 0 = sur
}

export interface Campo {
  var: VarKey;
  unidad: string;
  hora_utc: string;
  hora_lima: string;
  min: number;
  max: number;
  z: (number | null)[][]; // 70 x 35, fila 0 = sur
}

export interface Serie {
  pixel: { fila: number; col: number; lat: number; lon: number; altitud_m: number };
  horas_lima: string[];
  series: Record<VarKey, (number | null)[]>;
}

export interface Heladas {
  porcentaje_area: number;
  punto_mas_frio: { lat: number; lon: number; altitud_m: number; tmin_c: number; hora_lima: string };
}

// ---------------------------------------------------------------------------
// Rancha (regla CARAH). Formato de app/api/main.py: /api/zonas y /api/rancha
// ---------------------------------------------------------------------------
export interface Zona {
  nombre: string;
  lat: number;
  lon: number;
  altitud_m: number; // altitud del píxel de 3 km del modelo
}

export type ColorRancha = "rojo" | "amarillo" | "verde";
export type NivelRancha = "estricto" | "margen";
export type VentanaRancha = "24h" | "48h";

/** Rango [mín, máx] de humedad (%) y temperatura (°C) del pueblo en una ventana. */
export interface RangoRancha { hr: [number, number]; t: [number, number]; }

export interface Rancha {
  zona: string;
  altitud_m: number;
  color: ColorRancha; // rojo = riesgo estricto; amarillo = solo con margen; verde = sin riesgo
  mensaje: string;
  motivo: string | null; // solo si es verde: por qué no hay riesgo (frío, seco, etc.)
  inicio_lima: string | null; // "YYYY-MM-DD HH:00", primera hora favorable
  horas_favorables: Record<NivelRancha, Record<VentanaRancha, number>>;
  horas_analizadas: number; // máx. 48
  umbral_hr: Record<NivelRancha, number>;
  detalle?: Record<VentanaRancha, RangoRancha>;
  limitaciones: string;
}

export type CausaRancha = "frio" | "calor" | "seco" | "corto";

/** Una ventana (24 h o 48 h) de /api/rancha/mapa. Matrices de 70 x 35, fila 0 = sur. */
export interface VentanaMapaRancha {
  color: ColorRancha[][];
  causa: (CausaRancha | null)[][];
  horas_favorables: Record<NivelRancha, number[][]>;
}

export interface MapaRancha {
  desde_lima: string;
  hasta_lima: string;
  horas_analizadas: number;
  umbral_hr: Record<NivelRancha, number>;
  ventanas: Record<VentanaRancha, VentanaMapaRancha>;
  limitaciones: string;
}

async function get<T>(url: string, signal?: AbortSignal): Promise<T> {
  const r = await fetch(url, { signal });
  if (!r.ok) {
    let detalle = `${r.status} ${r.statusText}`;
    try {
      detalle = (await r.json()).detail ?? detalle;
    } catch {
      /* la respuesta no era JSON */
    }
    throw new Error(detalle);
  }
  return r.json() as Promise<T>;
}

export const api = {
  estado: () => (DEMO ? mock.estado() : get<Estado>("/api/estado")),
  meta: () => (DEMO ? mock.meta() : get<Meta>("/api/meta")),
  campo: (v: VarKey, hora: number, signal?: AbortSignal) =>
    get<Campo>(`/api/campo?var=${v}&hora=${hora}`, signal),
  serie: (lat: number, lon: number, signal?: AbortSignal) =>
    get<Serie>(`/api/serie?lat=${lat}&lon=${lon}`, signal),
  heladas: () => get<Heladas>("/api/heladas"),
  zonas: (signal?: AbortSignal) => (DEMO ? mock.zonas() : get<Zona[]>("/api/zonas", signal)),
  rancha: (zona: string, signal?: AbortSignal) =>
    DEMO ? mock.rancha(zona) : get<Rancha>(`/api/rancha?zona=${encodeURIComponent(zona)}`, signal),
  ranchaMapa: (signal?: AbortSignal) => (DEMO ? mock.ranchaMapa() : get<MapaRancha>("/api/rancha/mapa", signal)),
};
