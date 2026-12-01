# Migración a ArcGIS Online — SAO ENCA

Guía de referencia para migrar las tres vistas (Seguimiento ENCA, Bibliometría,
Biodiversidad) de la demo de Vercel a la app pública de SAO en ArcGIS Online.

> **Idea central:** no se migra "la app de Vercel". Se migran los **datos** (a
> capas/tablas alojadas de ArcGIS) y los **pipelines de Python** (para
> actualizarlas). La vista se reconstruye con los constructores no-code de
> ArcGIS. Lo ya hecho (datos limpios, llaves estables como `gadm_gid` /
> `taxon_key` / `ofc_id`, scripts reproducibles) es justo el insumo que ArcGIS
> consume. Nada se tira.

## 1. Las 3 piezas de ArcGIS y su equivalencia

| Pieza ArcGIS | Qué es | Equivale a |
| --- | --- | --- |
| Hosted Feature Layer / Hosted Table | El dato alojado, con URL REST (`.../FeatureServer/0`) | Los JSON/CSV del snapshot y de `export_for_arcgis` |
| App builder (Experience Builder / Dashboards / Instant Apps) | La vista (widgets no-code) | El frontend React (las 3 páginas) |
| Notebooks / ArcGIS API for Python | La automatización | Los pipelines (`gbif_bird_counts`, `classify_dataset`, `importar_enca_excel`) |

### Contenedor de presentación elegido (decisión)

Las 3 vistas de la demo (Biodiversidad, Bibliometría, ENCA) son **páginas
largas con scroll**, no tableros de una pantalla. Por eso el contenedor
principal es **ArcGIS Experience Builder** (páginas con secciones y scroll, lo
más parecido al frontend React), NO un Dashboard. El Dashboard sirve como
**resumen ejecutivo compacto** opcional y puede incrustarse dentro de la
Experience.

Esto es coherente con la integración final decidida en
`docs/deployment/wordpress-sao-embed.md`: la app de ArcGIS se embebe en el sitio
de SAO por **iframe** (como un vídeo de YouTube), y un iframe **admite scroll**.
Por tanto una página larga es válida; no hay que forzar todo a una pantalla.

Si la organización NO tuviera licencia de Experience Builder (verificar en
Contenido → Crear aplicación), el plan B es **Instant Apps** (también permite
apps con desplazamiento) o combinar Dashboards + Instant Apps. Todas reutilizan
las mismas 28 tablas.

La app pública (`moacolombia.org/enca/`, montada por jcgomez_dreamgis) ya usa
este modelo: su texto NO está escrito a mano, lo lee de una tabla alojada
(`ContenidoENCA_publico`, visible vía `.../FeatureServer/1/query?...`). Editar
"Polombia"→"Colombia" fue editar una fila de esa tabla. Nuestro trabajo es poblar
capas equivalentes con los datos de las 3 vistas.

## 2. Consumo de créditos (confirmado con doc. oficial de Esri)

Saldo de referencia (nov-2026): ~2.584 créditos; ~73 consumidos en 30 días
(casi todo almacenamiento base ya existente).

Tarifa oficial de Esri: **almacenamiento de features = 2,4 créditos por 10 MB al
mes** (cobro prorrateado por hora). Nuestras tablas son texto/cifras (pocas miles
de filas): TODA la biodiversidad pesa ~1-2 MB → **menos de 1 crédito/mes**; las
3 vistas juntas, del orden de 1 crédito/mes. Con 2.584 disponibles, se puede
alojar años sin preocupación.

- **Crear Dashboards / Experience Builder / apps: GRATIS** (no consume créditos;
  es configuración guardada, no cómputo).
- **Ver la app / hacer queries a las capas: GRATIS.** El uso público no gasta.
- **Alojar tablas de datos:** céntimos de crédito/mes (ver arriba).
- **Lo que SÍ gastaría (y NO usamos):** análisis espacial, geocodificación
  masiva, teselas (tile caching), o Notebooks corriendo mucho tiempo.

Conclusión: el riesgo de "gastar los créditos" no aplica a este tipo de datos ni
a este uso.

### "Crear aplicación" en ArcGIS Online = la vía nativa (no depende de nadie)

El menú **Contenido → Crear aplicación** ofrece los constructores no-code:
- **Dashboards** — cuadros de mando con gráficos, indicadores, listas, tablas,
  mapas y filtros. Es el equivalente directo de las vistas de Bibliometría y
  Biodiversidad. **La opción principal para este proyecto.**
- **Experience Builder** — máxima flexibilidad de diseño (combinar varias cosas).
- **Instant Apps / StoryMaps** — plantillas simples/narrativas.
El admin de SAO (RNOA_admin) tiene acceso a todo esto; NO se requiere a un
tercero. (El sitio `moacolombia.org` es externo; esta es la vía nativa ArcGIS,
alternativa e independiente.)

Conclusión: mostrar las 3 vistas (tablas + gráficos + un mapa por join) consume
poco y predecible. Para el mapa por departamento NO se suben geometrías: se unen
las cifras por `gadm_gid` con una capa oficial de límites (Living Atlas o las
capas `muni_depto_runap` ya presentes en la organización).

## 3. Flujo de datos de punta a punta

```
Pipelines Python (local o Notebook)
      │  generan datasets/CSV con llaves estables (gadm_gid, taxon_key, ofc_id…)
      ▼
Hosted Feature Layers / Tablas en ArcGIS Online
      │  URL REST (como ContenidoENCA_publico)
      ▼
App en Experience Builder / Dashboard (sección "Resultados" de la app pública)
```

## 3-bis. Lo que REALMENTE consume el sitio de Resultados (hallazgo decisivo)

Las llamadas reales de la página de Resultados revelan que el sitio NO lee datos
crudos ricos: lee **tablas resumidas simples** (cifra por fila), que HOY están
pobladas a mano. Servicios que consume:

| Servicio / capa | Contenido | Nota |
| --- | --- | --- |
| `indicadores_ENCA_publico/5` | 49 indicadores (`nombre`, `meta`, `valor_actual`, `eje`) | incluye Eje 5 |
| `indicadores_ENCA_publico/0` | 6 regiones (`numero_especies`, `proyecto_region`, `buenas_practicas`) | mapa por región |
| `indicadores_ENCA_publico/4` | 5 sectores (`participantes`, `recursos_invertidos`…) | Eje 2 |
| `muni_depto_runap_publico/2` | departamentos (`nombre_depto`, `especies_aves`) | requiere token; mapa por depto |

Clave: los indicadores 36–42 del Eje 5 son EXACTAMENTE las cifras que calcula el
pipeline de Biodiversidad, hoy puestas a mano:
`Número especies aves Colombia=1969`, `…endémicas=84`, `…amenazadas=72`,
`…por región`, `…por departamento`. **Nuestros pipelines pueden alimentar esas
mismas tablas con datos reales y actualizables.**

### Reencuadre de la migración (dos niveles)

- **Nivel 1 — Alimentar lo que el sitio YA muestra (prioridad, bajo riesgo):**
  actualizar con datos reales de los pipelines las tablas que el sitio ya lee
  (especies por región/departamento, amenazadas, endémicas…). El sitio pasa de
  cifras tecleadas a datos reproducibles, sin crear nada nuevo ni depender de
  jcgomez. La "actualización periódica" se vuelve: pipeline → sobrescribe estas
  tablas → el sitio se actualiza solo.
- **Nivel 2 — Vistas ricas nuevas (después):** gráficos por año, distribución
  por OFC, top familias, enlaces a GBIF, serie por especie… no caben en el
  modelo tabular actual del sitio; requieren ampliar el sitio (jcgomez) o una
  app ArcGIS embebida. Se aborda tras validar el Nivel 1.

## 3-ter. Inventario COMPLETO a migrar (checklist anti-espejismo)

Fuente de verdad: los datos de los pipelines (snapshot actual). Las cifras del
sitio están DESACTUALIZADAS y se reemplazan por estas. Todo lo de abajo debe
quedar visible en ArcGIS; marcar cada tabla al publicarla.

### Biodiversidad (de `biodiversidad/gbif/resumen.json`)
- [ ] `biodiv_resumen` — totales/fuente/fecha (1 fila): total_registros, nº especies, endémicas, amenazadas…
- [ ] `biodiv_publicadores` — 15 filas
- [ ] `biodiv_departamentos` — 33 (registros por depto; + gadm_gid y DANE)
- [ ] `biodiv_riqueza_departamentos` — 33 (especies por depto)
- [ ] `biodiv_regiones` — 6
- [ ] `biodiv_municipios` — 1117 (+ gadm_gid)
- [ ] `biodiv_anios` — serie por año
- [ ] `biodiv_tipos_registro` — 7
- [ ] `biodiv_iucn_categorias` — 9
- [ ] `biodiv_especies_amenazadas` — 111 (con serie por año + enlace GBIF)
- [ ] `biodiv_ordenes` — 29 · `biodiv_familias` — 91 · `biodiv_especies` — 1835
- [ ] `biodiv_historico` — 3 cortes

### Bibliometría (de `bibliometria/resumen.json`)
- [ ] `biblio_resumen` — totales + indicadores de colaboración (1 fila)
- [ ] `biblio_por_anio` (8) · `por_revista` (31) · `por_idioma` (6)
- [ ] `biblio_por_ofc` (11) + `catalogo_ofc` (11) + `sin_ofc`
- [ ] `biblio_por_tipo_documento` (18) · `por_acceso_abierto` (7)
- [ ] `biblio_instituciones_primer_autor` (10) · `instituciones_presencia` (10)
- [ ] `biblio_colaboracion_por_anio` (7) · `completitud` (5) · `aporte_por_fuente` (4)

### Seguimiento ENCA (de `ejes.json` + árboles)
- [ ] `enca_jerarquia` — 5 ejes / 12 metas / 26 objetivos / 54 indicadores / 83 actividades (una fila por elemento con nivel, codigo, texto, padre)

> Las tablas "ricas" (series, distribuciones, top-N, jerarquía) exceden lo que el
> sitio muestra hoy: por eso la app ArcGIS propia (Camino 2) es la vía para que
> TODO se vea sin depender de que el sitio se reprograme.

## 4. Qué capa/tabla crear por vista

- **Seguimiento ENCA:** 1 tabla `enca_jerarquia` (fila por elemento: `nivel`,
  `codigo`, `texto`, `padre_id`, `id`). Sale de `importar_enca_excel.py`.
- **Bibliometría:** `biblio_resumen`, `biblio_por_ofc`, y opcional
  `biblio_articulos`. Salen de `bibliometria_service` / el snapshot.
- **Biodiversidad:** tablas de cifras (`biodiv_departamentos`, `..._municipios`,
  `..._familias`, `..._ordenes`, `..._especies_amenazadas`, `..._por_anio`), que
  `export_for_arcgis.py` ya produce como CSV. Los MAPAS se hacen por join con la
  capa de límites usando `gadm_gid`.

## 5. Subir / actualizar datos: truncate + append sobre item EXISTENTE

Patrón ya implementado en `scripts/biodiversity_pilot/publish_to_arcgis.py`:
no se recrea el item (eso rompería la app que lo usa); se vacía y recarga.

```python
from arcgis.gis import GIS
gis = GIS("https://www.arcgis.com", "usuario", "password")   # o GIS(profile=...)
tabla = gis.content.get("ITEM_ID").tables[0]
tabla.delete_features(where="1=1")      # truncate
tabla.edit_features(adds=filas)         # append
```

- **Desde el IDE** (recomendado para iterar): `pip install arcgis`, autenticar,
  publicar. Queda en Git.
- **Desde un Notebook de ArcGIS** (para la actualización periódica/programada):
  `gis = GIS("home")` ya viene autenticado. El Notebook INVOCA el código del
  repo; no se duplica el pipeline dentro.

## 6. La vista (sin rehacer React)

Experience Builder o Dashboards: añadir las tablas a un Web Map/experiencia y
arrastrar widgets (tabla, gráfico de barras, lista, texto, mapa). Cada widget
apunta a una capa. Filtros y "ver detrás de la barra" se configuran sin código.
Los enlaces a GBIF (por especie/departamento, con `taxonKey`/`gadmGid`) se
replican como campo calculado con la URL o un widget de enlace.

### Dónde ponerlas — RESUELTO por investigación (sin depender de jcgomez)

El sitio público (`moacolombia.org/enca`) es un **sitio web externo** que lee un
"CMS casero" sobre ArcGIS: la tabla `ContenidoENCA_publico` (servicio PÚBLICO,
consultable sin credenciales por su REST). Su esquema es genérico:
`seccion` + `codigo` (jerárquico, 1.1, 1.2.1…) + `tipo_contenido` + `texto`.
El sitio pinta cada sección filtrando por `seccion` y renderiza según
`tipo_contenido` (Título, Subtítulo, Contenido, Nombre científico, Link…).

Hallazgos (descubiertos leyendo el servicio público, cero créditos):
- Secciones actuales: `Home`, `Eje 1`…`Eje 5`. **No existe aún una sección
  "Resultados"** con contenido → es nuestro hueco.
- `tipo_contenido = "Link"` guarda una URL en `texto` (ej.
  `https://runap.parquesnacionales.gov.co/cifras`): el sitio YA sabe renderizar
  un recurso externo desde una fila de contenido.

Dos caminos, con decisión tomada:
- **Camino 1 (CMS de texto):** meter las vistas como filas en
  `seccion="Resultados"`. Sirve SOLO para texto/enlaces; gráficos, mapas y
  filtros NO caben. DESCARTADO para vistas ricas.
- **Camino 2 (ELEGIDO): app ArcGIS propia embebida.** Montar un Dashboard /
  Experience Builder con nuestras tablas (gráficos, mapas, filtros), publicarlo,
  y que la sección "Resultados" lo embeba con un `Link`/iframe (mecanismo que el
  sitio ya soporta). Conserva toda la interactividad; es 100% nuestro; lo
  construimos y validamos end-to-end. **No requiere que jcgomez programe nada:**
  al final solo hay que añadir UNA fila tipo Link en "Resultados" apuntando a la
  app (un cambio de 2 minutos, o lo hace el admin RNOA).

Por tanto, podemos avanzar TODA la migración por nuestra cuenta; a jcgomez solo
se le pedirá, al final, enlazar la app en "Resultados" (o permiso para hacerlo).

### "Resultados" = sección "Eje 5" del sitio — y YA tiene los huecos de nuestras vistas

La pestaña "Resultados" del menú apunta a `moacolombia.org/enca/eje5`: es la
sección `Eje 5` de la tabla de contenido. Leyendo su contenido (público), el
sitio YA tiene escrita la narrativa que espera nuestras vistas:

| código | texto existente | vista que lo completa |
| --- | --- | --- |
| 6.4.1 / 6.4.2 | "Explora el mapa… número de especies **por región y por departamento**" | Biodiversidad (mapa por depto/región) |
| 6.8 / 6.9 | "Nuestro trabajo en **investigación y difusión**… publicaciones" | Bibliometría |

Es decir, el diseño del sitio ya anticipaba estos datos. Nuestra app
(Dashboard/Experience) se embebe donde esa narrativa lo pide. Queda por confirmar
(mirando el sitio o con un favor mínimo a jcgomez) con qué mecanismo exacto
embebe el sitio un recurso en esa zona (iframe directo, o una fila de contenido
tipo Link/embed).

### Esquema de la capa de límites (para mapas de biodiversidad)

`muni_depto_runap_v` (capa de municipios, 1122 polígonos) usa **código DANE**,
no GADM: `DPTO_CCDGO` (2 dígitos, p. ej. "25" Cundinamarca), `MPIO_CCDGO`
(5 dígitos), con nombres `DPTO_CNMBR` / `MPIO_CNMBR` en MAYÚSCULAS. NUESTROS
datos de biodiversidad usan GADM GID (`COL.11_2`). Para el join del mapa
coroplético hay que añadir un **puente DANE ↔ GADM** (33 departamentos; mapeo
pequeño y conocido). Se resuelve en nuestros datos antes de publicar. Nota: esta
capa es de departamento+municipio; para el mapa por departamento basta con el
`DPTO_CCDGO`.

## 7. Qué NO hacer (para no quedar en espejismo)

- No copiar el HTML de React en ArcGIS: la vista se reconstruye con widgets.
- No hardcodear cifras en la app: siempre leer de capas.
- No duplicar el pipeline dentro del Notebook: el Notebook invoca el código del repo.
- No recrear el item al actualizar: truncate + append sobre el existente.
- No poner credenciales en el repo ni en el Notebook: entorno / secrets.

## 8. Plan por fases

0. **Inventario (AHORA, cero créditos, cero cambios):**
   `scripts/arcgis/explorar_contenido.py` lista el contenido de la organización
   para ver qué existe (ContenidoENCA_publico, mapas por eje) y cómo está hecha
   la app de "Resultados".
1. **Piloto — Biodiversidad** (la más madura; ya tiene `publish_to_arcgis.py`):
   publicar 1–2 tablas, montar un Dashboard simple, validar el flujo entero.
2. **Mapas por `gadm_gid`:** join de cifras de departamento con la capa de límites.
3. **Bibliometría y Seguimiento ENCA:** publicar tablas y montar vistas.
4. **Automatización:** pipeline en un Notebook programado (mensual/anual).
5. **Publicación y permisos:** compartir capas y app como públicas, con el
   coordinador y jcgomez_dreamgis.

## 9. Autenticación del inventario (paso 0)

`scripts/arcgis/explorar_contenido.py` admite, sin guardar credenciales en el repo:
- Variables de entorno `ARCGIS_URL` / `ARCGIS_USERNAME` / `ARCGIS_PASSWORD`.
- `--perfil <nombre>` (perfil guardado de la ArcGIS API for Python).
- `--home` (si se ejecuta dentro de un Notebook de ArcGIS).

Es de SOLO LECTURA: lista items y, con `--item <id>`, muestra las capas/tablas y
campos de uno concreto. No crea ni modifica nada.

---

## Registro de publicación — tablas alojadas (nov-2026)

Las 28 tablas de las 3 vistas quedaron publicadas en ArcGIS Online como
**tablas alojadas sin geometría** (owner `RNOA_admin`, carpeta raíz), mediante
`scripts/arcgis/publicar_tablas.py --todas --perfil sao_rnoa --publicar`.

**Verificación de cierre** (script de conteo contra los CSV de
`outputs/arcgis_migracion/`):

- 28/28 tablas presentes; conteo de filas AGOL == conteo de filas CSV en todas.
- **0 capas con geometría** en total → confirmado que NINGUNA geocodificó
  (publicadas con `publish_parameters={"name": titulo, "locationType": "none"}`).
- Costo de geocodificación del lote: **0 créditos**. Único costo es
  almacenamiento prorrateado (~1 crédito/mes para las 3 vistas juntas).

### IDs de los items (para construir Dashboards / joins)

| Tabla (título) | Item id | Filas |
| --- | --- | --- |
| AU_biblio_aporte_por_fuente | 4fe627474bac466db86f298268639e54 | 4 |
| AU_biblio_catalogo_ofc | 64a6dcb4ccf647588af1876a5a3ab2f4 | 11 |
| AU_biblio_colaboracion_por_anio | d7abb4aba0054d8ab0048dd1983a8444 | 7 |
| AU_biblio_completitud | c0d4e6b9947d4b46a1f4d6baca521de1 | 5 |
| AU_biblio_instituciones_presencia | 9093bb90b6764816a321cdf7a69bf2ba | 10 |
| AU_biblio_instituciones_primer_autor | ed9a3dd2bcc34162bb9453ded2972d6f | 10 |
| AU_biblio_por_acceso_abierto | 860619b2f349475e962c191eee6c6842 | 7 |
| AU_biblio_por_anio | 08853f888c94471d87f9d8bd03599949 | 8 |
| AU_biblio_por_idioma | 4707053343d740a8ae72ae91284291f3 | 6 |
| AU_biblio_por_ofc | 070e9f57ec9a4c6ea8a770e2790b86fd | 11 |
| AU_biblio_por_revista | f85cbeae40714bd894c58598727b83bc | 31 |
| AU_biblio_por_tipo_documento | 6d3d7bb298c34cbaaa365571b5dcb002 | 18 |
| AU_biblio_resumen | dda37da05cd044c6994d68b81c11ae8b | 1 |
| AU_biodiv_anios | 01063d54647d4ad58cd273df899f6309 | 196 |
| AU_biodiv_departamentos | 1c21bd1434f744718a9744e6f75b7cdf | 33 |
| AU_biodiv_especies | bf1ebafae36d4b4386a98a8e1905b3be | 1835 |
| AU_biodiv_especies_amenazadas | 935cedf30c914b43abab2c793cb8ce16 | 111 |
| AU_biodiv_especies_amenazadas_por_anio | 0ce6f511a8184940a1d8b6a7c5e8ed98 | 2390 |
| AU_biodiv_familias | d9e346aa3bf949b3a1283a0c26b449e2 | 91 |
| AU_biodiv_iucn_categorias | 0f46b88ca3cd4fc0806ddb662f38091a | 9 |
| AU_biodiv_municipios | 3c798a8f0f23457c81a5c9f41c2fc796 | 1117 |
| AU_biodiv_ordenes | 0e68ab323a63402ba5131da84d0abb64 | 29 |
| AU_biodiv_publicadores | b401232e5e7e49c7a6db2e97da0f0695 | 15 |
| AU_biodiv_regiones | 0fd76fe266cd4f338e15118889d653a1 | 6 |
| AU_biodiv_resumen | b9fc5fe619f14d38a4c41fecbae03126 | 1 |
| AU_biodiv_riqueza_departamentos | fa4a567e58464f6b83e42328fbf8a644 | 33 |
| AU_biodiv_tipos_registro | 55a50a906d4342c6a2cbf9f43c55ddd4 | 7 |
| AU_enca_jerarquia | dd4f224f92904892b1f84b7db4bdb040 | 180 |

### Actualización periódica (anual)

Regenerar los CSV y re-ejecutar publica los cambios sin recrear los items
(truncate + append), por lo que los Dashboards que apunten a estos ids NO se
rompen:

```powershell
.venv\Scripts\python scripts\arcgis\generar_csv_arcgis.py
.venv\Scripts\python scripts\arcgis\publicar_tablas.py --todas --perfil sao_rnoa --publicar
```
