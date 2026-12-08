// Escalas de color y formato de textos.
import type { VarKey } from "./api";

// ---------------------------------------------------------------------------
// Escalas de color (fijas por variable, para que los colores no "salten" al
// mover el slider). Los valores fuera de rango se pintan con el color extremo.
// ---------------------------------------------------------------------------
type RGB = [number, number, number];
interface Parada { v: number; c: RGB }
export interface Escala { paradas: Parada[]; min: number; max: number }

const FRIO_CALOR: RGB[] = [[23, 63, 130], [64, 138, 201], [214, 230, 234], [246, 180, 104], [190, 62, 47]];

function escala(valores: number[], colores: RGB[]): Escala {
  const paradas = valores.map((v, k) => ({ v, c: colores[k] }));
  return { paradas, min: valores[0], max: valores[valores.length - 1] };
}

export const ESCALAS: Record<VarKey, Escala> = {
  // 0 °C queda en el color claro: azul = helada, naranja/rojo = cálido
  T: escala([-15, -7, 0, 10, 25], FRIO_CALOR),
  RH: escala([0, 50, 100], [[46, 52, 64], [64, 138, 201], [214, 230, 234]]),
  VEL: escala([0, 5, 10, 15], [[30, 38, 48], [64, 138, 201], [246, 180, 104], [190, 62, 47]]),
  U: escala([-12, -4, 0, 4, 12], FRIO_CALOR),
  V: escala([-12, -4, 0, 4, 12], FRIO_CALOR),
};

export const SIN_DATO = "#1a2029";

export function colorDe(valor: number | null, e: Escala): string {
  if (valor === null || !Number.isFinite(valor)) return SIN_DATO;
  const p = e.paradas;
  if (valor <= p[0].v) return `rgb(${p[0].c.join(",")})`;
  if (valor >= p[p.length - 1].v) return `rgb(${p[p.length - 1].c.join(",")})`;
  const k = p.findIndex((s) => valor <= s.v);
  const a = p[k - 1];
  const b = p[k];
  const t = (valor - a.v) / (b.v - a.v);
  const rgb = a.c.map((ch, i) => Math.round(ch + (b.c[i] - ch) * t));
  return `rgb(${rgb.join(",")})`;
}

/** Degradado CSS vertical (máximo arriba) con las paradas en su posición real. */
export function degradado(e: Escala): string {
  const partes = [...e.paradas]
    .reverse()
    .map((s) => `rgb(${s.c.join(",")}) ${(((e.max - s.v) / (e.max - e.min)) * 100).toFixed(1)}%`);
  return `linear-gradient(to bottom, ${partes.join(", ")})`;
}

/** n valores equiespaciados entre a y b (incluidos). */
export function linspace(a: number, b: number, n: number): number[] {
  return Array.from({ length: n }, (_, k) => a + ((b - a) * k) / (n - 1));
}

// ---------------------------------------------------------------------------
// Números y coordenadas
// ---------------------------------------------------------------------------
/** Usa el signo menos tipográfico (−) en vez del guion. */
export function num(v: number | null | undefined, dec = 1): string {
  if (v === null || v === undefined || !Number.isFinite(v)) return "—";
  return v.toFixed(dec).replace("-", "−");
}

/** 4520 -> "4 520" */
export function miles(v: number): string {
  return Math.round(v).toString().replace(/\B(?=(\d{3})+(?!\d))/g, " ");
}

export const lat = (v: number) => `${Math.abs(v).toFixed(3)}° ${v < 0 ? "S" : "N"}`;
export const lon = (v: number) => `${Math.abs(v).toFixed(3)}° ${v < 0 ? "O" : "E"}`;

// ---------------------------------------------------------------------------
// Fechas: la API entrega la hora de Lima como "YYYY-MM-DD HH:00".
// Se arman a mano para no depender de la zona horaria del navegador.
// ---------------------------------------------------------------------------
const DIAS = ["Dom", "Lun", "Mar", "Mié", "Jue", "Vie", "Sáb"];

function partes(s: string) {
  const [fecha, hora] = s.split(" ");
  const [y, m, d] = fecha.split("-").map(Number);
  const dia = DIAS[new Date(Date.UTC(y, m - 1, d)).getUTCDay()];
  const dd = String(d).padStart(2, "0");
  const mm = String(m).padStart(2, "0");
  return { dia, dd, mm, hh: hora.slice(0, 5) };
}

/** "2026-12-02 04:00" -> "Mié 02/12 · 04:00" */
export function horaLarga(s: string): string {
  const p = partes(s);
  return `${p.dia} ${p.dd}/${p.mm} · ${p.hh}`;
}

/** "2026-12-02 04:00" -> "MIÉ 04:00" */
export function horaCorta(s: string): string {
  const p = partes(s);
  return `${p.dia.toUpperCase()} ${p.hh}`;
}

/** "2026-12-02 04:00" -> "Mié 02/12" */
export function dia(s: string): string {
  const p = partes(s);
  return `${p.dia} ${p.dd}/${p.mm}`;
}

const DIAS_LARGOS = ["domingo", "lunes", "martes", "miércoles", "jueves", "viernes", "sábado"];

/**
 * "2026-12-02 04:00" -> "Empieza hoy a las 04:00" / "Empieza mañana a las 04:00" /
 * "Empieza el jueves a las 04:00". "Hoy" es la fecha actual en Lima (UTC-5, sin
 * horario de verano), no la del navegador.
 */
export function inicioRelativo(s: string): string {
  const [fecha, hora] = s.split(" ");
  const [y, m, d] = fecha.split("-").map(Number);
  const lima = new Date(Date.now() - 5 * 3600_000);
  const hoy = Date.UTC(lima.getUTCFullYear(), lima.getUTCMonth(), lima.getUTCDate());
  const inicio = Date.UTC(y, m - 1, d);
  const dif = Math.round((inicio - hoy) / 86_400_000);
  const cuando = dif <= 0 ? "hoy" : dif === 1 ? "mañana" : `el ${DIAS_LARGOS[new Date(inicio).getUTCDay()]}`;
  return `Empieza ${cuando} a las ${hora.slice(0, 5)}`;
}

/** "2026-12-02 05:11" (fecha de actualización) -> "02/12 05:11" */
export function actualizado(s: string): string {
  const [fecha, hora] = s.split(" ");
  const [, m, d] = fecha.split("-");
  return `${d}/${m} ${hora}`;
}
