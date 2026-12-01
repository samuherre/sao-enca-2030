#!/usr/bin/env python3
"""Añade (o actualiza) la fila "Otros publicadores" en AU_biodiv_publicadores.

En la demo de Vercel, el gráfico de publicadores incluye una barra "Otros
publicadores" = total nacional de registros − suma de los publicadores del
ranking. Es un valor DERIVADO (no un publicador real de GBIF), pero se replica
para que la vista quede igual que lo validado con SAO (Julián).

Para ser honestos y trazables, la fila se marca con ``org_key = "__OTROS__"`` y
``nombre = "Otros publicadores"``. Así se distingue de las organizaciones reales
y se puede recalcular/retirar sin ambigüedad.

Idempotente: si la fila ya existe (por ``org_key = __OTROS__``) se ACTUALIZA; no
se duplica. Útil para la actualización anual (cuando cambie el total).

El valor se recalcula SIEMPRE a partir de los datos actuales:
    otros = total_registros_ocurrencia (AU_biodiv_resumen)
            − suma de registros de los publicadores reales (org_key != __OTROS__)

dry-run por defecto; ``--aplicar`` para actuar. 0 créditos (solo edición de
features). Se ejecuta con TU sesión; nunca maneja la contraseña.

USO:
    python scripts/arcgis/agregar_otros_publicadores.py --perfil sao_rnoa
    python scripts/arcgis/agregar_otros_publicadores.py --perfil sao_rnoa --aplicar
"""

from __future__ import annotations

import argparse
import os
import sys

_ITEM_RESUMEN = "b9fc5fe619f14d38a4c41fecbae03126"      # AU_biodiv_resumen
_ITEM_PUBLICADORES = "b401232e5e7e49c7a6db2e97da0f0695"  # AU_biodiv_publicadores
_MARCA = "__OTROS__"
_NOMBRE = "Otros publicadores"


class OtrosError(RuntimeError):
    pass


def _conectar(perfil: str | None, usar_home: bool):
    try:
        from arcgis.gis import GIS
    except ImportError as error:  # pragma: no cover
        raise OtrosError("El paquete 'arcgis' no está instalado: pip install arcgis") from error
    if usar_home:
        return GIS("home")
    if perfil:
        return GIS(profile=perfil)
    url = os.environ.get("ARCGIS_URL")
    usuario = os.environ.get("ARCGIS_USERNAME")
    password = os.environ.get("ARCGIS_PASSWORD")
    if not (url and usuario and password):
        raise OtrosError(
            "Faltan credenciales. Usa --home, --perfil <nombre>, o define "
            "ARCGIS_URL / ARCGIS_USERNAME / ARCGIS_PASSWORD."
        )
    return GIS(url, usuario, password)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description='Añade/actualiza la fila "Otros publicadores".'
    )
    parser.add_argument("--perfil", help="Perfil guardado de la ArcGIS API.")
    parser.add_argument("--home", action="store_true", help="GIS('home').")
    parser.add_argument("--aplicar", action="store_true",
                        help="Ejecuta de verdad (por defecto es dry-run).")
    args = parser.parse_args(argv)

    try:
        gis = _conectar(args.perfil, args.home)
        print(f"Conectado como: {gis.users.me.username}")

        resumen = gis.content.get(_ITEM_RESUMEN).tables[0]
        pub = gis.content.get(_ITEM_PUBLICADORES).tables[0]

        total = resumen.query(where="1=1", return_geometry=False).features[0] \
            .attributes["total_registros_ocurrencia"]
        feats = pub.query(where="1=1", return_geometry=False).features

        reales = [f for f in feats if f.attributes.get("org_key") != _MARCA]
        existente = next((f for f in feats if f.attributes.get("org_key") == _MARCA), None)
        suma_reales = sum(f.attributes["registros_ocurrencia"] for f in reales)
        otros = total - suma_reales
        rank_otros = len(reales) + 1  # va al final del ranking

        print(f"  total nacional:        {total:,}")
        print(f"  suma publicadores:     {suma_reales:,}  ({len(reales)} reales)")
        print(f"  OTROS publicadores =   {otros:,}")
        if otros <= 0:
            raise OtrosError("El valor 'Otros' no es positivo; no se añade (no se inventa).")

        atributos = {
            "rank": rank_otros,
            "org_key": _MARCA,
            "nombre": _NOMBRE,
            "registros_ocurrencia": otros,
        }

        if not args.aplicar:
            accion = "ACTUALIZARÍA" if existente else "AÑADIRÍA"
            print(f"\nMODO DRY-RUN. {accion} la fila: {atributos}")
            print("Añade --aplicar para actuar.")
            return 0

        if existente is not None:
            atributos["OBJECTID"] = existente.attributes["OBJECTID"]
            res = pub.edit_features(updates=[{"attributes": atributos}])
            ok = res.get("updateResults", [{}])[0].get("success")
            print(f"\nFila 'Otros publicadores' ACTUALIZADA (ok={ok}).")
        else:
            res = pub.edit_features(adds=[{"attributes": atributos}])
            ok = res.get("addResults", [{}])[0].get("success")
            print(f"\nFila 'Otros publicadores' AÑADIDA (ok={ok}).")
    except OtrosError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
