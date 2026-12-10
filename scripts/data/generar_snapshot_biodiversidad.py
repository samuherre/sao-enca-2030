#!/usr/bin/env python3
"""Genera el snapshot de BIODIVERSIDAD del frontend desde el servicio (sin HTTP).

Escribe ``frontend/public/api-snapshot/biodiversidad/gbif/resumen.json`` a partir
del último corte almacenado en ``outputs/biodiversity_pilot/gbif/`` (lo que deja
el pipeline de GBIF). NO necesita levantar el servidor FastAPI ni PostgreSQL:
llama directamente a ``BiodiversidadService.resumen_almacenado()``.

Pensado para la ACTUALIZACIÓN AUTOMÁTICA (GitHub Actions): tras refrescar el
corte de GBIF, este script regenera solo el JSON de biodiversidad que consume la
vista pública. Después deben correr los dos resolvers que reañaden las claves de
enlace (``gbif_portal_key`` y ``gadm_gid``), igual que en
``regenerar_snapshot_demo.py``:

    1. scripts/data/generar_snapshot_biodiversidad.py   (este)
    2. scripts/data/resolver_claves_gbif_portal.py
    3. scripts/data/resolver_gadm_departamentos.py

No regenera ENCA ni Bibliometría: esas vistas no cambian en el corte mensual de
GBIF (su snapshot se regenera aparte, solo cuando se re-ingieren esos datos).

USO:
    python scripts/data/generar_snapshot_biodiversidad.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parents[2]
# Permite ``import backend...`` al ejecutar el script directamente (sin instalar
# el paquete), igual que hace el backend en ejecución local.
if str(_REPO) not in sys.path:
    sys.path.insert(0, str(_REPO))
_DESTINO = (
    _REPO / "frontend" / "public" / "api-snapshot"
    / "biodiversidad" / "gbif" / "resumen.json"
)


def main() -> int:
    # Import diferido: el backend solo se necesita al generar (no al importar).
    try:
        from backend.src.services.biodiversidad_service import BiodiversidadService
    except Exception as error:  # pragma: no cover
        print(f"ERROR: no se pudo importar el servicio de biodiversidad: {error}",
              file=sys.stderr)
        return 1

    try:
        resumen = BiodiversidadService().resumen_almacenado()
    except Exception as error:
        print(f"ERROR: no se pudo generar el resumen almacenado: {error}",
              file=sys.stderr)
        return 1

    # Serializar igual que lo haría la API (Pydantic v2 / v1).
    datos = resumen.model_dump(mode="json") if hasattr(resumen, "model_dump") \
        else json.loads(resumen.json())

    _DESTINO.parent.mkdir(parents=True, exist_ok=True)
    _DESTINO.write_text(
        json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    total = datos.get("total_registros_ocurrencia")
    print(f"Snapshot de biodiversidad generado: {_DESTINO}")
    print(f"  total_registros_ocurrencia = {total}")
    print("Recuerda correr luego los resolvers (gbif_portal_key, gadm_gid).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
