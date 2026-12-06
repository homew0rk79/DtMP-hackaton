// Datos sintéticos para probar la interfaz sin la API: se activan con ?demo en la URL.
// NO son pronósticos reales.
import type { Estado } from "./api";

const pausa = <T>(v: T, ms = 150) => new Promise<T>((ok) => setTimeout(() => ok(v), ms));

/** Fecha local como "YYYY-MM-DD HH:MM". */
function ahoraTexto(): string {
  const d = new Date();
  const p = (n: number) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`;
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
};
