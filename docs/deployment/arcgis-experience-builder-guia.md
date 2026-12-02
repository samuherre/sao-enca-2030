# Guía paso a paso — Experience Builder (SAO ENCA)

Contenedor principal de las 3 vistas (Biodiversidad, Bibliometría, Seguimiento
ENCA). Experience Builder arma **páginas web con scroll y secciones**, lo más
parecido al frontend de la demo de Vercel. Reutiliza las 28 tablas ya publicadas
(carpeta `SAO - Observatorio`) y el web map `AU_biodiv_mapa_web`.

> **Decisión (aprobada por Julián):** se construye la app ArcGIS propia
> (Experience `AU_experiencia_observatorio`) con su URL pública — "camino 1".
> La integración dentro de la sección "Resultados" del sitio actual se coordina
> DESPUÉS, con el producto ya en mano. El **estilo** (imágenes de fondo,
> colores) se ajusta al FINAL, una vez montado todo el contenido; Julián pidió
> algo sencillo ("un par de fotos de fondo y poco más").

> Para QUÉ tabla/campo usa cada gráfico o KPI, consulta la referencia de datos:
> `docs/deployment/arcgis-dashboards-guia.md`. Esta guía explica el CÓMO montar
> la página; aquella, el QUÉ dato va en cada elemento.

---

## 0. Antes de empezar: ¿tienes Experience Builder?

Verifícalo: **Contenido → Crear aplicación** y mira el desplegable.

- Si aparece **"Experience Builder"** → sigue esta guía.
- Si NO aparece → tu licencia no lo incluye. Usa el **plan B (Instant Apps)**,
  sección 6 de este documento. Todo lo demás (tablas, datos) es igual.

---

## 1. Crear la Experience

1. **Contenido → Crear aplicación → Experience Builder**.
2. Elige una plantilla con scroll. Recomendada: **"Desplazamiento" / "Scrolling"**
   (una sola página larga) o **"En blanco (desplazamiento completo)"**. Evita las
   plantillas de "pantalla completa fija" si quieres el scroll tipo Vercel.
3. Se abre el editor. Guarda ya con un nombre: arriba, **Guardar** →
   título `AU_experiencia_observatorio`.

## 2. Estructura de la página (secciones con scroll)

La idea: una **página** por vista, o una sola página larga con **bloques**. Lo
más parecido a Vercel es una página larga dividida en secciones apiladas.

- Panel izquierdo **Página** (Page): puedes crear varias páginas
  (Biodiversidad / Bibliometría / ENCA) y un menú para saltar entre ellas, o
  una sola con todo.
- Dentro de una página, el layout se arma con el widget **"Sección"** o
  **"Columna/Fila"**: arrástralos desde el panel **Insertar widget** (izquierda).
- Cada sección contiene widgets (texto, gráfico, lista, mapa). Las secciones se
  **apilan verticalmente** → eso da el scroll.

### Plantilla sugerida de la página Biodiversidad (orden de secciones)

1. **Texto** (cabecera): título "Biodiversidad — Aves de Colombia (GBIF)" +
   fuente/cobertura/fecha.
2. **Fila de 3 KPIs** (widget Indicador ×3): registros, en millones, publicadores.
3. **Mapa** (web map `AU_biodiv_mapa_web`).
4. **Gráfico**: registros por región.
5. **Gráfico**: registros por departamento.
6. **Gráfico**: especies por departamento (riqueza).
7. **Gráfico**: registros por año.
8. **Gráficos circulares**: tipo de registro / categorías UICN.
9. **Listas**: publicadores, top especies, órdenes, familias, municipios.
10. **Tabla**: especies amenazadas.

(Bibliometría y ENCA: misma idea, con los elementos de la referencia de datos.)

## 3. Insertar cada widget

Desde el panel **Insertar** (izquierda), arrastra el widget a la sección:

- **Texto**: escribe directamente (cabeceras, explicaciones).
- **Gráfico** (Chart): al soltarlo pide **seleccionar datos** → elige la tabla
  (p. ej. `AU_biodiv_regiones`). Luego:
  - Tipo: Barras / Línea / Circular.
  - **Categoría/eje**: el campo de texto o año.
  - **Valor/Número**: el campo numérico (Suma de `registros_ocurrencia` /
    `conteo`, según la tabla).
  - Orden: descendente por el valor.
- **Lista** (List): elige la tabla; configura la plantilla de cada fila para
  mostrar `nombre` + número; ordena por `rank` ascendente; limita el nº de filas.
- **Tabla** (Table): elige la tabla y marca las columnas a mostrar.
- **Mapa** (Map): selecciona el **web map** `AU_biodiv_mapa_web`.
- **Indicador/KPI**: en Experience Builder puede ser el widget **"Texto"** con un
  valor dinámico, o incrustar el Dashboard de KPIs. Lo más simple: insertar un
  widget **"Gráfico → Indicador/Número"** si tu versión lo trae, apuntando a
  `AU_biodiv_resumen`.

> Cada widget tiene, a la derecha, un panel de **Contenido** (datos) y otro de
> **Estilo** (tamaño, color). Dale a los gráficos un **alto generoso** para que
> no se vean apretados (el problema que tenía el Dashboard no ocurre aquí porque
> la sección crece con scroll).

## 4. Navegación entre vistas (si usas varias páginas)

- Añade el widget **"Menú"** o **"Lista de páginas"** arriba, para saltar entre
  Biodiversidad / Bibliometría / ENCA.
- O deja una sola página larga y un menú de "anclas" a cada sección.

## 5. Publicar y compartir

1. Arriba, **Guardar** y luego **Publicar**.
2. Comparte la Experience a nivel **organización** mientras la revisas; a
   **público** solo cuando esté lista (y también las 28 tablas a público:
   `python scripts/arcgis/organizar_tablas.py --perfil sao_rnoa --nivel public --aplicar`).
3. Copia el **enlace** o el **iframe** de la Experience (menú Compartir →
   Insertar) para embeberlo en la sección Resultados del sitio de SAO.

---

## 6. Plan B — Instant Apps (si no hay Experience Builder)

Instant Apps también crea apps con desplazamiento y está en casi todas las
licencias.

1. **Contenido → Crear aplicación → Instant Apps**.
2. Plantilla recomendada: **"Exhibit"** (secciones con scroll y texto) o
   **"Sidebar"** (mapa + panel lateral con gráficos).
3. Elige como base el web map `AU_biodiv_mapa_web`.
4. Añade "diapositivas"/secciones y, en cada una, texto + un gráfico (apuntando
   a las tablas `AU_*`). Es menos flexible que Experience Builder pero cumple.
5. Publicar y compartir igual que en la sección 5.

> Si ni Experience Builder ni el "Exhibit" de Instant Apps convencen, el último
> recurso es combinar: un **Dashboard** compacto (KPIs + mapa + gráficos clave)
> embebido en una página simple. Pero para contenido largo, Experience
> Builder/Exhibit son mejores.

---

## 7. Qué NO se replica igual que en Vercel (y por qué está bien)

- **"Otros publicadores"**: en Vercel era una barra calculada en el navegador
  (total − suma del top). La tabla `AU_biodiv_publicadores` solo trae los 15
  reales. Mostrar 15 es más honesto; si SAO lo pide, se añade por script una
  fila "Otros" calculada.
- **Enlaces "Ver en GBIF"** por fila: en Vercel cada fila enlaza a GBIF por
  `gadm_gid`/`gbif_portal_key`. En listas/tablas de ArcGIS se puede configurar
  un campo como enlace, pero es opcional.
- **Escala logarítmica**: disponible en el gráfico según la versión; si no, usar
  lineal o top-N (no es un error, es una adaptación visual).
