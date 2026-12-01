#!/usr/bin/env python3
"""Prepara las tablas AU_ para los constructores de apps (Experience Builder).

Aplica **alias legibles** a los campos de las tablas/capas alojadas, para que al
insertar un gráfico/lista en Experience Builder los ejes y leyendas salgan ya
bien escritos (p. ej. "Registros de ocurrencia" en vez de
`registros_ocurrencia`). Esto ahorra el retoque manual de cada widget.

Qué hace y qué NO:
  - Cambia SOLO el ``alias`` de cada campo (metadato de presentación). NO toca
    datos, ni nombres reales de campo, ni geometría. Es reversible y **no
    consume créditos**.
  - NO renombra claves técnicas (join/enlace): gadm_gid, taxon_key, species_key,
    gbif_portal_key, org_key, dane_depto, ofc_id, CodDepto, created_*/last_edited_*.
  - **dry-run por defecto:** sin ``--aplicar`` solo informa qué cambiaría.

Seguridad: se ejecuta con TU sesión (perfil/env/home). Nunca maneja contraseña.

USO:
    python scripts/arcgis/preparar_tablas_para_apps.py --perfil sao_rnoa
    python scripts/arcgis/preparar_tablas_para_apps.py --perfil sao_rnoa --aplicar
"""

from __future__ import annotations

import argparse
import os
import sys

_PREFIJOS = ("AU_biodiv_", "AU_biblio_", "AU_enca_")

# Mapeo global nombre_de_campo -> alias legible (aprobado). Se aplica a cualquier
# tabla que tenga ese campo. Los campos no listados se dejan como están.
_ALIAS = {
    # Comunes
    "registros_ocurrencia": "Registros de ocurrencia",
    "conteo": "Artículos",
    "clave": "Categoría",
    "nombre": "Nombre",
    "rank": "#",
    "anio": "Año",
    "especies": "Especies",
    "departamento": "Departamento",
    "region": "Región",
    "etiqueta": "Categoría",
    "codigo": "Código",
    # Bibliometría
    "total_articulos": "Total de artículos",
    "grado_colaboracion": "Grado de colaboración",
    "rcc": "RCC (Egghe)",
    "total_publicaciones": "Total de publicaciones",
    "publicaciones_individuales": "Publicaciones individuales",
    "publicaciones_colaborativas": "Publicaciones colaborativas",
    "total_firmas": "Total de firmas",
    "autores_unicos": "Autores únicos",
    "una_institucion": "Una institución",
    "nacional": "Nacional",
    "internacional": "Internacional",
    "fuente": "Fuente",
    "definicion": "Definición",
    "numero": "Número",
    "pendientes_revision": "Pendientes de revisión",
    "posibles_duplicados": "Posibles duplicados",
    "articulos_sin_autoria": "Artículos sin autoría",
    "publicaciones_internacionales": "Publicaciones internacionales",
    "publicaciones_interinstitucionales": "Publicaciones interinstitucionales",
    "sin_ofc": "Sin OFC",
    "con_dato": "Con dato",
    "total": "Total",
    "campo": "Campo",
    # Biodiversidad
    "total_registros_ocurrencia": "Registros de ocurrencia",
    "n_especies": "Número de especies",
    "n_especies_amenazadas": "Especies amenazadas",
    "n_especies_endemicas": "Especies endémicas",
    "n_familias": "Familias",
    "n_ordenes": "Órdenes",
    "nombre_cientifico": "Nombre científico",
    "nombre_comun": "Nombre común",
    "iucn_etiqueta": "Categoría UICN",
    "endemica": "Endémica",
    "extraido_utc": "Extraído (UTC)",
    # ENCA
    "nivel": "Nivel",
    "texto": "Descripción",
    "padre_codigo": "Código padre",
    "nombre_depto": "Departamento",
    "especies_aves": "Especies de aves",
}

# Claves técnicas que NO se tocan (join/enlace o metadatos del sistema).
_NO_TOCAR = {
    "gadm_gid", "taxon_key", "species_key", "gbif_portal_key", "org_key",
    "dane_depto", "ofc_id", "coddepto", "objectid", "fid", "globalid",
    "created_user", "created_date", "last_edited_user", "last_edited_date",
}


class PrepError(RuntimeError):
    pass


def _conectar(perfil: str | None, usar_home: bool):
    try:
        from arcgis.gis import GIS
    except ImportError as error:  # pragma: no cover
        raise PrepError("El paquete 'arcgis' no está instalado: pip install arcgis") from error
    if usar_home:
        return GIS("home")
    if perfil:
        return GIS(profile=perfil)
    url = os.environ.get("ARCGIS_URL")
    usuario = os.environ.get("ARCGIS_USERNAME")
    password = os.environ.get("ARCGIS_PASSWORD")
    if not (url and usuario and password):
        raise PrepError(
            "Faltan credenciales. Usa --home, --perfil <nombre>, o define "
            "ARCGIS_URL / ARCGIS_USERNAME / ARCGIS_PASSWORD."
        )
    return GIS(url, usuario, password)


def _capa_de(item):
    """Devuelve la tabla (o capa) principal del item, o None."""
    try:
        if item.tables:
            return item.tables[0]
    except Exception:
        pass
    try:
        if item.layers:
            return item.layers[0]
    except Exception:
        pass
    return None


def _plan_alias(capa) -> list[tuple[str, str, str]]:
    """Lista (campo, alias_actual, alias_nuevo) para los campos a cambiar."""
    cambios = []
    for f in capa.properties.fields:
        nombre = f["name"]
        if nombre.lower() in _NO_TOCAR:
            continue
        nuevo = _ALIAS.get(nombre)
        if not nuevo:
            continue
        actual = f.get("alias") or nombre
        if actual != nuevo:
            cambios.append((nombre, actual, nuevo))
    return cambios


def _aplicar_alias(capa, cambios) -> None:
    """Actualiza los alias con update_definition (solo metadato)."""
    nuevos_campos = []
    objetivo = {c[0]: c[2] for c in cambios}
    for f in capa.properties.fields:
        if f["name"] in objetivo:
            nuevos_campos.append({"name": f["name"], "alias": objetivo[f["name"]]})
    if nuevos_campos:
        capa.manager.update_definition({"fields": nuevos_campos})


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Aplica alias legibles a las tablas AU_ para Experience Builder."
    )
    parser.add_argument("--perfil", help="Perfil guardado de la ArcGIS API.")
    parser.add_argument("--home", action="store_true", help="GIS('home').")
    parser.add_argument("--aplicar", action="store_true",
                        help="Ejecuta de verdad (por defecto es dry-run).")
    args = parser.parse_args(argv)

    try:
        gis = _conectar(args.perfil, args.home)
        print(f"Conectado como: {gis.users.me.username}")
        me = gis.users.me.username
        items = [i for i in gis.content.search(f"owner:{me}", item_type="Feature Service", max_items=400)
                 if i.title.startswith(_PREFIJOS)]
        items.sort(key=lambda x: x.title)
        if not args.aplicar:
            print("MODO DRY-RUN: no se tocará ArcGIS. Añade --aplicar para actuar.\n")
        total_cambios = 0
        for it in items:
            capa = _capa_de(it)
            if capa is None:
                print(f"  (sin capa) {it.title}")
                continue
            cambios = _plan_alias(capa)
            if not cambios:
                continue
            total_cambios += len(cambios)
            print(f"== {it.title} ==  ({len(cambios)} alias)")
            for campo, actual, nuevo in cambios:
                print(f"   {campo:34} '{actual}' -> '{nuevo}'")
            if args.aplicar:
                _aplicar_alias(capa, cambios)
                print("   aplicado.")
        print(f"\nTotal de alias {'aplicados' if args.aplicar else 'a aplicar'}: {total_cambios}")
    except PrepError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
