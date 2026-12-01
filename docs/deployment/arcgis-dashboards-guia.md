# Guía de construcción — widgets ArcGIS (SAO ENCA)

> **Nota de contenedor (leer antes):** el contenedor principal de las 3 vistas
> es **Experience Builder** (páginas con scroll), no un Dashboard de pantalla
> fija. Ver `docs/deployment/arcgis-experience-builder-guia.md` y la decisión en
> `arcgis-migration.md`. Esta guía sigue siendo válida como **referencia de
> datos**: qué tabla, qué campo y qué estadística usa cada elemento. Esos
> mismos widgets (indicador, gráfico, lista, tabla, mapa) existen tanto en
> Dashboards como, de forma equivalente, en Experience Builder.

Referencia única y ordenada de los elementos de las 3 vistas de la demo de
Vercel: **Biodiversidad**, **Bibliometría** y **Seguimiento ENCA**. Cada elemento
indica qué tabla usar, qué campo y qué estadística.

> Todas las tablas están en la carpeta **`SAO - Observatorio`**, compartidas a
> nivel organización. Los nombres de campo son EXACTOS (cópialos tal cual).

---

## 0. Cómo funcionan los widgets (leer una vez)

El editor de un widget tiene estas pestañas a la izquierda: **Datos**,
(**Indicador** / **Gráfico** / etc.), **General**, **Acciones**, **Accesibilidad**.
Solo necesitas tocar **Datos** y **General** en la mayoría.

Conceptos que confunden:

- **Capa**: la tabla de la que salen los datos. Se elige con "Cambiar".
- **Filtro**: recorta FILAS (p. ej. "solo nivel = eje"). **Déjalo vacío** salvo
  que la tabla indique un filtro. NO es el campo a mostrar.
- **Tipo de valor → Estadística vs Entidad**:
  - **Estadística**: calcula UN número agregando filas (Suma, Recuento, Máx…).
  - **Entidad**: muestra el valor de un campo de UNA fila concreta.
- **Estadística (operación)**:
  - **Suma**: suma el campo de todas las filas.
  - **Recuento**: cuenta cuántas filas hay (ignora el valor).
- **Regla de oro para tablas `*_resumen`** (tienen UNA sola fila): usa
  **Estadística = Suma** + el campo. Así muestras el valor de esa única fila.
- Para "¿cuántas filas hay?" (p. ej. nº de fuentes) usa **Recuento**.

### Tipos de widget que usarás

| Widget | Para qué | Pide |
| --- | --- | --- |
| **Indicador** | una cifra grande (KPI) | tabla + estadística + campo |
| **Gráfico serie** | barras o líneas | tabla + categoría (eje) + valor |
| **Gráfico circular** | proporciones (pie/dona) | tabla + categoría + valor |
| **Lista** | ranking/listado | tabla + campo(s) + orden |
| **Tabla** | tabla completa | tabla + columnas |
| **Mapa** | mapa | un **Web Map** (no una capa suelta) |

### Layout (dividir el lienzo)

Arrastra un widget nuevo hacia un **borde** de otro: aparecen zonas azules
(arriba/abajo/izq/der); suéltalo y el lienzo se divide. Redimensiona arrastrando
la línea gris entre widgets. Empieza simple: KPIs arriba en fila, gráficos y
mapa debajo.

---

## 1. DASHBOARD BIODIVERSIDAD

Título sugerido del dashboard: **Biodiversidad — Aves de Colombia (GBIF)**.

### 1.1 KPIs (widget Indicador) — tabla `AU_biodiv_resumen`

Esta tabla tiene **1 fila**. Para los cuatro: Tipo de valor = **Estadística**,
Estadística = **Suma**, Filtro = **vacío**. Solo cambia el campo y el título.

| Título (General) | Campo | Valor esperado |
| --- | --- | --- |
| Registros de ocurrencia (aves) | `total_registros_ocurrencia` | 20.092.384 |
| Número de especies | `n_especies` | 1.835 |
| Especies amenazadas | `n_especies_amenazadas` | 111 |
| Especies endémicas | `n_especies_endemicas` | 37 |

(Opcionales con los mismos pasos: `n_familias` = 91, `n_ordenes` = 29.)

### 1.2 Gráficos y listas

| Elemento (como en Vercel) | Widget | Tabla | Categoría (eje) | Valor | Notas |
| --- | --- | --- | --- | --- | --- |
| Registros por región ENCA | Gráfico serie (barras) | `AU_biodiv_regiones` | `region` | `registros_ocurrencia` | ordena desc. |
| Registros por departamento | Gráfico serie (barras horiz.) | `AU_biodiv_departamentos` | `departamento` | `registros_ocurrencia` | |
| Especies por departamento (riqueza) | Gráfico serie (barras) | `AU_biodiv_riqueza_departamentos` | `departamento` | `especies` | es nº de especies, no registros |
| Registros por año | Gráfico serie (línea o barras) | `AU_biodiv_anios` | `anio` | `registros_ocurrencia` | eje temporal |
| Tipo de registro | Gráfico circular | `AU_biodiv_tipos_registro` | `etiqueta` | `registros_ocurrencia` | |
| Categorías UICN | Gráfico circular | `AU_biodiv_iucn_categorias` | `etiqueta` | `registros_ocurrencia` | |
| Principales publicadores | Lista | `AU_biodiv_publicadores` | — | muestra `nombre` + `registros_ocurrencia` | ordenar por `rank` asc. |
| Top especies | Lista | `AU_biodiv_especies` | — | `nombre` + `registros_ocurrencia` | ordenar por `rank` asc.; limita a 10-25 |
| Órdenes | Lista o barras | `AU_biodiv_ordenes` | `nombre` | `registros_ocurrencia` | |
| Familias | Lista o barras | `AU_biodiv_familias` | `nombre` | `registros_ocurrencia` | |
| Municipios | Lista | `AU_biodiv_municipios` | — | `nombre` + `registros_ocurrencia` | 1.117 filas; usa orden `rank` y límite |
| Especies amenazadas | Tabla | `AU_biodiv_especies_amenazadas` | — | `nombre_cientifico`, `iucn_etiqueta`, `registros_ocurrencia`, `endemica` | |

### 1.3 Mapa

- Widget **Mapa** → selecciona el Web Map **`AU_biodiv_mapa_web`** (ya creado,
  pinta especies por departamento, join DANE).
- Activa en sus ajustes: **Leyenda** y **Acercar/Alejar**. Barra de escala =
  Línea. El resto, desactivado.

---

## 2. DASHBOARD BIBLIOMETRÍA

Título sugerido: **Bibliometría — Publicaciones científicas**.

### 2.1 KPIs (widget Indicador) — tabla `AU_biblio_resumen`

Tabla de **1 fila**. Tipo de valor = **Estadística**, Estadística = **Suma**,
Filtro = **vacío**. Cambia campo y título.

| Título | Campo | Valor esperado |
| --- | --- | --- |
| Artículos | `total_articulos` | 2.240 |
| Publicaciones colaborativas | `publicaciones_colaborativas` | 1.550 |
| Autores únicos (aprox.) | `autores_unicos` | 6.381 |
| Grado de colaboración | `grado_colaboracion` | 0,75 |

> `grado_colaboracion` y `rcc` son decimales. En **Indicador → formato de
> número**, pon 2-3 decimales para que no se redondee a 1.

Para "Fuentes" (nº de fuentes): widget Indicador, tabla
`AU_biblio_aporte_por_fuente`, Estadística = **Recuento** (cuenta filas).

### 2.2 Tabla de indicadores de colaboración

En Vercel es una tabla de pares etiqueta→valor. En ArcGIS la forma simple es
poner varios **Indicadores** pequeños (uno por métrica) o un widget **Tabla**
sobre `AU_biblio_resumen` mostrando estas columnas:

`total_publicaciones`, `publicaciones_individuales`,
`publicaciones_colaborativas`, `total_firmas`, `autores_unicos`,
`publicaciones_internacionales`, `publicaciones_interinstitucionales`,
`grado_colaboracion`, `rcc`.

### 2.3 Gráficos y listas

| Elemento (Vercel) | Widget | Tabla | Categoría | Valor | Notas |
| --- | --- | --- | --- | --- | --- |
| Artículos por año | Gráfico serie (barras) | `AU_biblio_por_anio` | `clave` | `conteo` | eje temporal |
| Distribución por OFC | Gráfico serie (barras horiz.) | `AU_biblio_por_ofc` | `nombre` | `conteo` | |
| Artículos por revista | Gráfico serie (barras horiz.) | `AU_biblio_por_revista` | `clave` | `conteo` | 31 filas |
| Artículos por idioma | Gráfico circular | `AU_biblio_por_idioma` | `clave` | `conteo` | |
| Artículos por tipo de documento | Gráfico serie (barras) | `AU_biblio_por_tipo_documento` | `clave` | `conteo` | |
| Tipo de acceso (abierto) | Gráfico circular | `AU_biblio_por_acceso_abierto` | `clave` | `conteo` | |
| Instituciones — primer autor | Gráfico serie (barras horiz.) | `AU_biblio_instituciones_primer_autor` | `clave` | `conteo` | top 10 |
| Instituciones — presencia | Gráfico serie (barras horiz.) | `AU_biblio_instituciones_presencia` | `clave` | `conteo` | top 10 |
| Colaboración por año | Gráfico serie (barras apiladas) | `AU_biblio_colaboracion_por_anio` | `anio` | `una_institucion`, `nacional`, `internacional` | 3 series apiladas |
| Grado de colaboración por OFC | Tabla | `AU_biblio_por_ofc` | — | `nombre`, `conteo`, `grado_colaboracion` | |
| Catálogo OFC (fichas) | Tabla / Lista | `AU_biblio_catalogo_ofc` | — | `numero`, `nombre`, `definicion` | texto oficial |

---

## 3. DASHBOARD SEGUIMIENTO ENCA

Título sugerido: **Seguimiento ENCA — Ejes, metas e indicadores**.

Fuente única: tabla `AU_enca_jerarquia` (180 filas; columnas: `nivel`, `codigo`,
`texto`, `padre_codigo`). El campo `nivel` toma estos valores (en minúscula):
`eje`, `meta`, `objetivo`, `indicador`, `actividad`.

### 3.1 KPIs (widget Indicador) — tabla `AU_enca_jerarquia`

Aquí SÍ se usa Filtro + Recuento. Para cada uno: Tipo de valor = **Estadística**,
Estadística = **Recuento**, y en **Filtro** añade la condición `nivel` **es** el
valor indicado.

| Título | Filtro | Valor esperado |
| --- | --- | --- |
| Ejes | `nivel = eje` | 5 |
| Metas | `nivel = meta` | 12 |
| Objetivos | `nivel = objetivo` | 26 |
| Indicadores | `nivel = indicador` | 54 |
| Actividades | `nivel = actividad` | 83 |

> Cómo poner el filtro: en la sección **Filtro**, campo = `nivel`, operador =
> **es** (equals), valor = `eje` (o el que toque). Un solo filtro por indicador.

### 3.2 Visualizaciones

| Elemento | Widget | Tabla | Config |
| --- | --- | --- | --- |
| Elementos por nivel | Gráfico serie (barras) o circular | `AU_enca_jerarquia` | categoría = `nivel`, valor = Recuento |
| Listado jerárquico | Tabla | `AU_enca_jerarquia` | columnas `nivel`, `codigo`, `texto`, `padre_codigo`; ordenar por `codigo` |

> La vista ENCA de Vercel es navegación jerárquica (drill-down), sin gráficos ni
> progreso (campos de avance/estado están PENDING_VALIDATION, no existen aún).
> En ArcGIS se replica con los KPIs de conteo + la tabla jerárquica. El
> drill-down fino (eje→meta→…) puede añadirse después con "Acciones" entre
> widgets si SAO lo pide.

---

## 4. Patrón rápido para cualquier Indicador

1. "+" → **Indicador**.
2. **Datos** → "Cambiar" → elige la tabla (pestaña Mi contenido → `SAO - Observatorio`).
3. **Filtro**: vacío (salvo ENCA, que lleva `nivel = ...`).
4. **Tipo de valor**: Estadística.
5. **Estadística**: Suma (tablas `*_resumen`) o Recuento (contar filas).
6. **Campo**: el de la tabla de arriba.
7. **General → Título**: el texto de la tabla.
8. **Listo**.

## 5. Patrón rápido para cualquier Gráfico

1. "+" → **Gráfico serie** (barras/línea) o **Gráfico circular**.
2. **Datos** → "Cambiar" → la tabla.
3. **Categoría** (eje / "campo de categoría"): la columna de texto/año.
4. **Valor / Estadística**: el campo numérico (normalmente Suma de `conteo` o
   `registros_ocurrencia`).
5. **Ordenar**: descendente por el valor (o por `rank`/`codigo` donde aplique).
6. **General → Título**.
7. **Listo**.

---

## 6. Al terminar los 3 dashboards

- Compartir los dashboards (y, si faltara, las tablas) a nivel **público** solo
  cuando estén revisados. Para las tablas:
  `python scripts/arcgis/organizar_tablas.py --perfil sao_rnoa --nivel public --aplicar`
- Enlazar los 3 dashboards en la sección **Resultados** (Eje 5) del sitio, que
  es lo pedido por Julián.
