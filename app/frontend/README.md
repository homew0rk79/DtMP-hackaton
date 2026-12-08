# Frontend · Alerta de rancha (pronóstico 3 km)

React + Vite (TypeScript). Diseño basado en el frame de Figma "Pronóstico Cordillera Blanca".
Consume la API de `app/api/main.py`.

## Requisitos

- Node.js LTS (https://nodejs.org)
- La API corriendo desde la raíz del repo. Genera y renueva `app/salidas/prediccion.npz` sola (ver el paso 5 del README principal).

## Desarrollo (dos terminales)

```bash
# Terminal 1: raíz del repo, con el venv activo
uvicorn app.api.main:app --reload

# Terminal 2
cd app/frontend
npm install        # solo la primera vez
npm run dev        # abre http://localhost:5173
```

Vite reenvía `/api/...` a `http://127.0.0.1:8000` (ver `vite.config.ts`).

## Producción / demo (un solo servidor)

```bash
cd app/frontend
npm run build      # genera app/frontend/dist
cd ../..
uvicorn app.api.main:app
# abre http://127.0.0.1:8000
```

## Pantallas

| Dirección | Pantalla |
|---|---|
| `#alerta` (por defecto) | **Mi alerta**: el productor elige su pueblo y ve el semáforo, las horas de riesgo en 24 y 48 h y "Ver detalles". El pueblo se recuerda en el celular (`localStorage`, clave `rancha.zona`). |
| `#mapa` | **Mapa**: riesgo por píxel de 3 km, los 12 pueblos y una lista. Tocar un pueblo solo lo ubica; no cambia el de Mi alerta. |
| `#tecnico` | **Vista técnica**: mapas de HR, T y viento por hora y serie de un punto. |

La navegación usa el hash de la URL (no React Router) para que recargar la página funcione igual en `npm run dev` y servido por FastAPI.

## Modo demo

Agrega `?demo` a la dirección (por ejemplo, `http://localhost:5173/?demo`) para usar datos inventados de `src/mock.ts` en Mi alerta y el Mapa, sin API ni modelo. Aparece la etiqueta "Datos sintéticos". La vista técnica no tiene modo demo. **No usar en el video ni en la entrega**: el producto debe mostrar el pronóstico GFS actual.

## Archivos

| Archivo | Qué hace |
|---|---|
| `src/App.tsx` | Marco de la app: encabezado, pestañas, navegación por hash y avisos de error |
| `src/pantallas/MiAlerta.tsx` | Pantalla Mi alerta |
| `src/pantallas/MapaRancha.tsx` | Pantalla Mapa |
| `src/pantallas/VistaTecnica.tsx` | Vista técnica |
| `src/componentes/HeatMap.tsx` | Mapa 70×35 en SVG (lo usan el Mapa y la vista técnica) |
| `src/api.ts` | Llamadas a la API y sus tipos; decide si usar `mock.ts` en modo demo |
| `src/mock.ts` | Datos inventados del modo demo |
| `src/formato.ts` | Escalas de color y formato de fechas y números |
| `src/index.css` | Estilos |

Notas:
- La fila 0 de los datos es el SUR; en el SVG se dibuja en `y = 69 - i` para que el sur quede abajo.
- Las escalas de color de la vista técnica son fijas por variable (p. ej. T de −15 a 25 °C) para que los colores no cambien de significado al mover el slider. Se ajustan en `ESCALAS` (`src/formato.ts`).
