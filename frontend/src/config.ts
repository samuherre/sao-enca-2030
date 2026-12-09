// Configuración de entorno del frontend (SAO ENCA 2030).
//
// La URL base de la API se obtiene EXCLUSIVAMENTE de una variable de entorno,
// nunca de una ruta absoluta de máquina ni de un valor hardcodeado
// (structure.md §26, tech.md §19).
//
// Vite solo expone al cliente las variables con prefijo `VITE_`, por lo que la
// variable conceptual `API_URL` (structure.md/tech.md) se define como
// `VITE_API_URL`. Documentada en `frontend/.env.example`.

/** URL base de la API del backend (p. ej. http://localhost:8000). */
export const API_URL: string = import.meta.env.VITE_API_URL ?? "";

// --- Modo estático (sin backend) --------------------------------------------
//
// El despliegue público (embebido en el sitio del RNOA) no tiene backend ni
// base de datos: el frontend lee un "snapshot" de la API congelado como
// archivos JSON en `public/api-snapshot/` (generado con
// `scripts/export_static_snapshot.py` / `regenerar_snapshot_demo.py`, y
// refrescado periódicamente por el workflow de actualización automática).
//
// Se activa definiendo `VITE_STATIC_MODE=true` al compilar (así se hace en el
// build de Vercel, ver `frontend/.env.production`). En desarrollo local normal
// queda desactivado y la app consume la API real como siempre.
//
// En modo estático las acciones de ESCRITURA (crear entidades) se deshabilitan
// porque no hay servidor que las persista; la vista pública es de solo lectura.
export const STATIC_MODE: boolean =
  (import.meta.env.VITE_STATIC_MODE ?? "").toString().toLowerCase() === "true";

/** Ruta base (relativa) del snapshot estático de la API dentro de `public/`. */
export const STATIC_SNAPSHOT_BASE = "/api-snapshot";

// --- Bloques de uso interno -------------------------------------------------
//
// Algunos bloques son de ADMINISTRACIÓN/trazabilidad, no para el público final
// (p. ej. "Detalles técnicos" de Biodiversidad: histórico de ejecuciones y CSV
// para ArcGIS). En el despliegue público se ocultan. Se pueden reactivar para
// uso interno definiendo `VITE_MOSTRAR_USO_INTERNO=true` al compilar.
export const MOSTRAR_USO_INTERNO: boolean =
  (import.meta.env.VITE_MOSTRAR_USO_INTERNO ?? "").toString().toLowerCase() === "true";
