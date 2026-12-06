import { mock } from "./mock";

// Con ?demo en la URL las pantallas usan datos sintéticos (mock.ts) y no llaman a la API.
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
  meta: () => get<Meta>("/api/meta"),
  campo: (v: VarKey, hora: number, signal?: AbortSignal) =>
    get<Campo>(`/api/campo?var=${v}&hora=${hora}`, signal),
  serie: (lat: number, lon: number, signal?: AbortSignal) =>
    get<Serie>(`/api/serie?lat=${lat}&lon=${lon}`, signal),
  heladas: () => get<Heladas>("/api/heladas"),
};
