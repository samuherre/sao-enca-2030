# Checklist fiel de las 3 vistas (Vercel → Experience Builder)

Lista EXHAUSTIVA, en orden de aparición, de cada elemento de las 3 vistas de la
demo de Vercel, para montar la Experience **sin omitir nada** y poder comparar
1:1 contra Vercel. Marca cada casilla al replicarla.

Convención: cada elemento indica **tabla ArcGIS** y **campos**. Los textos de
cabecera/explicación van en widgets de **Texto**; los números en **Indicador**;
las distribuciones en **Gráfico**; los rankings en **Lista/Tabla**; el mapa en
**Mapa (web map)**.

---

## VISTA 1 — BIODIVERSIDAD (página "Biodiversidad")

- [ ] **Título (h2):** "Biodiversidad — Datos de GBIF"
- [ ] **Descripción:** "Cifras de registros de ocurrencia de aves en Colombia
  obtenidas de GBIF mediante consultas agregadas. Útil para dimensionar cuánta
  información de aves del país está documentada en la fuente y quién la aporta."
- [ ] **Cabecera-ficha (CabeceraResumen):** FUENTE = "GBIF — Global Biodiversity
  Information Facility"; Grupo taxonómico = Aves; Cobertura geográfica = Colombia;
  Datos actualizados a = (fecha de `extraido_utc`).
- [ ] **KPI 1** (Indicador · `AU_biodiv_resumen` · `total_registros_ocurrencia`):
  "Registros de ocurrencia (aves, Colombia)" · subtítulo "Total agregado
  reportado por GBIF" · valor 20.092.384.
- [ ] **KPI 2** (Indicador · `AU_biodiv_resumen` · `total_registros_ocurrencia`,
  formato millones): "En millones" · subtítulo "Equivalente aproximado del total"
  · valor 20,09 M.
- [ ] **KPI 3** (Indicador · `AU_biodiv_publicadores` · Recuento): "Publicadores
  principales" · subtítulo "Organizaciones que más aportan (ver gráfico)" · 15.
- [ ] **Principales publicadores** — Gráfico barras horizontales, escala log ·
  `AU_biodiv_publicadores` · categoría `nombre` · valor `registros_ocurrencia` ·
  incluye "Otros publicadores" (fila `__OTROS__`).
  - [ ] Texto explicativo (escala logarítmica) y nota al pie (enlaces GBIF).
  - [ ] Tabla: `#`, Nombre, Registros de ocurrencia.
- [ ] **Tipo de registro** — Gráfico barras horiz. (log) · `AU_biodiv_tipos_registro`
  · categoría `etiqueta` · valor `registros_ocurrencia`.
  - [ ] Texto: "Naturaleza del registro según GBIF…". Tabla asociada.
- [ ] **Registros por departamento** — Gráfico barras horiz. ·
  `AU_biodiv_departamentos` · `departamento` · `registros_ocurrencia`.
  - [ ] Texto explicativo + nota "registros sin departamento". Tabla.
  - [ ] **Por región geográfica de la ENCA** (sub-bloque) · `AU_biodiv_regiones`
    · `region` · `registros_ocurrencia` · gráfico + tabla.
- [ ] **Especies por departamento** (riqueza) — Gráfico barras ·
  `AU_biodiv_riqueza_departamentos` · `departamento` · `especies`.
  - [ ] Texto "Número de especies distintas…". Tabla.
- [ ] **Registros por municipio** — Gráfico barras (top 25) · `AU_biodiv_municipios`
  · `nombre` · `registros_ocurrencia` · con buscador. Tabla top.
- [ ] **Registros por año** — Gráfico barras verticales · `AU_biodiv_anios` ·
  `anio` · `registros_ocurrencia`.
  - [ ] Sub-gráfico "Por décadas" (selector lineal/log) + buscador de año.
- [ ] **Por grupo taxonómico** — dos gráficos barras horiz.:
  - [ ] Órdenes (log) · `AU_biodiv_ordenes` · `nombre` · `registros_ocurrencia` + tabla + buscador.
  - [ ] Familias (lineal) · `AU_biodiv_familias` · `nombre` · `registros_ocurrencia` + tabla + buscador.
- [ ] **Especies** — dos tablas (top 5 / últimas 5) · `AU_biodiv_especies` ·
  `nombre` + `registros_ocurrencia` · con buscador. (Sin gráfico.)
- [ ] **Especies amenazadas** — `AU_biodiv_iucn_categorias` (tabla por categoría:
  `etiqueta` + `registros_ocurrencia`) + selector de especie de
  `AU_biodiv_especies_amenazadas` con gráfico por año
  (`AU_biodiv_especies_amenazadas_por_anio`: `anio` + `registros_ocurrencia`).
- [ ] **Mapa de registros (GBIF)** — en Vercel son selectores que enlazan al mapa
  de calor de GBIF; en ArcGIS lo reemplaza el **web map `AU_biodiv_mapa_web`**
  (coroplético de especies por departamento). Título "Mapa de registros".
- [ ] **Qué muestra y qué no** (LimitacionesCard) — bloque de texto con la lista
  de limitaciones. Copiar el texto.
- [ ] (Uso interno, OPCIONAL) Detalles técnicos: histórico de cortes + exportaciones.
  No es necesario replicarlo en la vista pública.

---

## VISTA 2 — BIBLIOMETRÍA (página "Bibliometría")

- [ ] **Título (h2):** "Bibliometría — todas las fuentes"
- [ ] **Descripción:** "Análisis consolidado del conjunto combinado de todas las
  fuentes procesadas (datasets: …). La clasificación por OFC está pendiente de
  validación con SAO."
- [ ] **Criterios de selección** (CriteriosSeleccion) — bloque de texto explicativo.
- [ ] **Filtro por año** — en Vercel es un desplegable que recarga todo. En
  ArcGIS/EXB se puede poner un **filtro/selector** por `anio` sobre las tablas, o
  dejarlo sin filtro inicialmente (anotarlo si se posterga).
- [ ] **Botón descargar CSV** — opcional; enlace de descarga.
- [ ] **KPI 1** (Indicador · `AU_biblio_resumen` · `total_articulos`): "Artículos"
  · 2.240.
- [ ] **KPI 2** (Indicador · `AU_biblio_aporte_por_fuente` · Recuento): "Fuentes".
- [ ] **Indicadores de colaboración** (Tabla · `AU_biblio_resumen`): filas
  `total_publicaciones`, `publicaciones_individuales`,
  `publicaciones_colaborativas`, `total_firmas`, `autores_unicos`,
  `publicaciones_internacionales`, `publicaciones_interinstitucionales`,
  `grado_colaboracion` (0,75), `rcc` (0,551). + nota metodológica del RCC.
- [ ] **Artículos por año** — Gráfico barras (+línea acumulada) · `AU_biblio_por_anio`
  · `clave` · `conteo`.
- [ ] **Distribución por OFC** — Gráfico barras horiz. · `AU_biblio_por_ofc` ·
  `nombre` · `conteo` · + barra "Otros" = `sin_ofc`. + tabla Grado de Colaboración
  por OFC (`nombre`, `conteo`, `grado_colaboracion`).
  - [ ] Explicación OFC (texto) + catálogo OFC (`AU_biblio_catalogo_ofc`).
- [ ] **Artículos por fuente/revista** — Gráfico barras horiz. · `AU_biblio_por_revista`
  · `clave` · `conteo`.
- [ ] **Artículos por idioma** — Gráfico barras · `AU_biblio_por_idioma` · `clave` · `conteo`.
- [ ] **Artículos por tipo de documento** — Gráfico barras · `AU_biblio_por_tipo_documento`.
- [ ] **Tipo de acceso (abierto)** — Gráfico · `AU_biblio_por_acceso_abierto`.
- [ ] **Instituciones — primer autor (top 10)** — barras horiz. ·
  `AU_biblio_instituciones_primer_autor` · `clave` · `conteo`.
- [ ] **Instituciones — presencia (top 10)** — barras horiz. ·
  `AU_biblio_instituciones_presencia`.
- [ ] **Tipo de colaboración por año** — barras APILADAS · `AU_biblio_colaboracion_por_anio`
  · `anio` · series `una_institucion`, `nacional`, `internacional`.

---

## VISTA 3 — SEGUIMIENTO ENCA (página "Seguimiento ENCA")

- [ ] **Título + descripción** de la vista.
- [ ] **5 KPIs** (Indicador · `AU_enca_jerarquia` · Recuento con filtro `nivel`):
  - [ ] Ejes (`nivel = eje`) = 5
  - [ ] Metas (`nivel = meta`) = 12
  - [ ] Objetivos (`nivel = objetivo`) = 26
  - [ ] Indicadores (`nivel = indicador`) = 54
  - [ ] Actividades (`nivel = actividad`) = 83
- [ ] **Listado jerárquico** — Tabla · `AU_enca_jerarquia` · columnas `nivel`,
  `codigo`, `texto`, `padre_codigo` · ordenar por `codigo`.
- [ ] (Opcional) Gráfico "elementos por nivel" · categoría `nivel` · Recuento.

> La vista ENCA de Vercel es navegación jerárquica (drill-down) sin gráficos ni
> progreso (campos de avance/estado = PENDING_VALIDATION, no existen). Replicarla
> con los KPIs de conteo + la tabla jerárquica es fiel al estado actual.

---

## Notas de fidelidad (diferencias aceptadas con Vercel)

- **"Otros publicadores"**: replicado como fila `__OTROS__` (valor derivado).
- **Escala logarítmica**: usar si la versión del gráfico la ofrece; si no,
  lineal/top-N (adaptación visual, no cambia el dato).
- **Enlaces "Ver en GBIF" por fila**: opcionales; configurables como campo-enlace.
- **Mapa**: en Vercel enlaza al heatmap de GBIF; en ArcGIS es el coroplético
  propio `AU_biodiv_mapa_web` (mejor, nativo).
- **Detalles técnicos / histórico / exportaciones**: uso interno; no van en la
  vista pública.
