# Frontend · Pronóstico 3 km

React + Vite (TypeScript). Diseño basado en el frame de Figma "Pronóstico Cordillera Blanca".
Consume la API de `app/api/main.py`.

## Requisitos

- Node.js LTS (https://nodejs.org)
- La API corriendo y `app/salidas/prediccion.npz` generado (`python app/ejemplo_producto.py --horas 48`)

## Desarrollo (dos terminales)

```bash
# Terminal 1 — raíz del repo, con el venv activo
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

## Archivos

| Archivo | Qué hace |
|---|---|
| `src/api.ts` | Todas las llamadas a la API y sus tipos |
| `src/formato.ts` | Escalas de color por variable y formato de fechas/números |
| `src/App.tsx` | Pantalla: estado, controles, mapa 70×35, panel del punto |
| `src/index.css` | Estilos del diseño de Figma |

Notas:
- La fila 0 de los datos es el SUR; en el SVG se dibuja en `y = 69 - i` para que el sur quede abajo.
- Las escalas de color son fijas por variable (p. ej. T de −15 a 25 °C) para que los colores no cambien de significado al mover el slider. Se ajustan en `ESCALAS` (`src/formato.ts`).
