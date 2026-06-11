#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cliente de referencia para el endpoint NO oficial de posiciones de buses en tiempo real
de la app "TransMi App" (TransMilenio, Bogota).

AVISO DE USO RESPONSABLE
------------------------
- Este es un proyecto NO oficial, sin afiliacion con TransMilenio S.A., con fines educativos.
- El endpoint no esta documentado y puede cambiar o dejar de funcionar sin previo aviso.
- Respeta la cadencia natural de la app: deja al menos ~20-30 s entre consultas por ruta.
  No martilles el servidor, no escanees ni fuerces. Cachea y comparte para reducir carga.
- Provee tus PROPIOS identificadores appid/uuid (de tu propia captura). Nunca uses los de
  otra persona ni los publiques. Ver docs/metodologia.md y docs/uso-responsable.md.

Uso:
    python examples/client.py --ruta 1 --nombre Universidades --once
    python examples/client.py --ruta 1 --nombre Universidades --watch --interval 30
"""

import argparse
import json
import os
import sys
import time

import requests

# --- Constantes no sensibles (configuracion por defecto del cliente) ---
BASE_URL = "https://tmsa-transmiapp-shvpc.uc.r.appspot.com"
ENDPOINT = "/buses"

# Cabeceras observadas en la app. Son NO sensibles. El user-agent es configurable.
APP_VERSION = "2.9.5"
DEFAULT_USER_AGENT = "okhttp/4.12.0"

# Intervalo minimo permitido entre peticiones (segundos), por respeto a la cadencia natural.
MIN_INTERVAL = 20
DEFAULT_INTERVAL = 30

# Timeout de red por peticion (segundos).
REQUEST_TIMEOUT = 15


def _cargar_dotenv_si_existe():
    """Carga variables desde un archivo .env si existe, sin dependencias externas.

    Solo define variables que NO esten ya en el entorno. Lineas vacias o que empiezan
    por '#' se ignoran. Formato esperado: CLAVE=valor.
    """
    ruta_env = os.path.join(os.path.dirname(__file__), "..", ".env")
    ruta_env = os.path.abspath(ruta_env)
    if not os.path.isfile(ruta_env):
        return
    try:
        with open(ruta_env, "r", encoding="utf-8") as f:
            for linea in f:
                linea = linea.strip()
                if not linea or linea.startswith("#") or "=" not in linea:
                    continue
                clave, _, valor = linea.partition("=")
                clave = clave.strip()
                valor = valor.strip().strip('"').strip("'")
                if clave and clave not in os.environ:
                    os.environ[clave] = valor
    except OSError:
        # Si no se puede leer el .env, seguimos con el entorno tal cual.
        pass


def _construir_headers(user_agent: str) -> dict:
    """Construye las cabeceras del request.

    Los identificadores appid/uuid se leen de variables de entorno. NUNCA se hardcodean
    valores reales: por defecto van vacios y se avisa al usuario.
    """
    appid = os.environ.get("TRANSMIAPP_APPID", "")
    uuid = os.environ.get("TRANSMIAPP_UUID", "")

    if not appid or not uuid:
        print(
            "[aviso] No se encontraron TRANSMIAPP_APPID / TRANSMIAPP_UUID.\n"
            "        Debes proveer TUS PROPIOS identificadores (de tu propia captura).\n"
            "        Copia .env.example a .env y rellenalos, o exporta las variables de\n"
            "        entorno. Ver docs/metodologia.md y docs/uso-responsable.md.\n"
            "        Sin ellos, es muy probable que el servidor rechace la peticion.",
            file=sys.stderr,
        )

    return {
        "content-type": "application/json; charset=UTF-8",
        "version": APP_VERSION,
        "user-agent": user_agent,
        "accept-encoding": "gzip",  # requests descomprime gzip automaticamente
        "appid": appid,
        "uuid": uuid,
    }


def get_buses(ruta: str, nombre: str, user_agent: str = DEFAULT_USER_AGENT) -> list:
    """Consulta el endpoint y devuelve la lista de buses en servicio en la ruta.

    Args:
        ruta: numero de servicio de la ruta (p.ej. "1").
        nombre: nombre del destino/ruta (p.ej. "Universidades").
        user_agent: User-Agent a enviar (honesto si despliegas un servicio).

    Returns:
        Lista de dicts, un dict por bus. Ver esquema en docs/endpoint.md.
    """
    url = BASE_URL + ENDPOINT
    headers = _construir_headers(user_agent)
    payload = {"ruta": str(ruta), "Nombre": str(nombre)}

    respuesta = requests.post(url, headers=headers, json=payload, timeout=REQUEST_TIMEOUT)
    respuesta.raise_for_status()
    datos = respuesta.json()  # requests maneja gzip de forma transparente
    if not isinstance(datos, list):
        # El endpoint deberia devolver un array; si no, devolvemos algo iterable.
        return [datos]
    return datos


def _imprimir_buses(buses: list) -> None:
    """Imprime de forma legible la lista de buses."""
    if not buses:
        print("No hay buses reportados ahora mismo para esta ruta.")
        return
    print(f"Buses en servicio: {len(buses)}")
    for bus in buses:
        print(
            "  - id={id} label={label} lat={lat} lon={lon} "
            "rumbo={ang} pos={pos}m ultimo={lasttime}".format(
                id=bus.get("id"),
                label=bus.get("label"),
                lat=bus.get("latitude"),
                lon=bus.get("longitude"),
                ang=bus.get("angulo"),
                pos=bus.get("posicion"),
                lasttime=bus.get("lasttime"),
            )
        )


def _banner_uso_responsable(interval: int) -> None:
    """Imprime un recordatorio de uso responsable antes de entrar en modo continuo."""
    print("=" * 70)
    print("MODO CONTINUO (--watch) - USO RESPONSABLE")
    print(f"  Intervalo entre consultas: {interval} s (minimo permitido: {MIN_INTERVAL} s).")
    print("  No martilles el servidor: respeta la cadencia natural de la app (~22 s).")
    print("  Cachea y comparte los datos para reducir carga. Pulsa Ctrl+C para salir.")
    print("=" * 70)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Cliente de referencia (NO oficial, uso responsable) del endpoint de buses en "
            "tiempo real de TransMi App."
        )
    )
    parser.add_argument("--ruta", required=True, help='Numero de servicio de la ruta, p.ej. "1".')
    parser.add_argument(
        "--nombre", required=True, help='Nombre del destino/ruta, p.ej. "Universidades".'
    )
    parser.add_argument(
        "--user-agent",
        default=DEFAULT_USER_AGENT,
        help="User-Agent a enviar (usa uno honesto si despliegas un servicio).",
    )

    modo = parser.add_mutually_exclusive_group()
    modo.add_argument(
        "--once",
        action="store_true",
        help="Hace UNA sola peticion e imprime los buses (modo por defecto).",
    )
    modo.add_argument(
        "--watch",
        action="store_true",
        help="Modo continuo: consulta de forma periodica respetando el intervalo.",
    )

    parser.add_argument(
        "--interval",
        type=int,
        default=DEFAULT_INTERVAL,
        help=(
            f"Segundos entre consultas en modo --watch (por defecto {DEFAULT_INTERVAL}; "
            f"minimo {MIN_INTERVAL})."
        ),
    )

    args = parser.parse_args(argv)

    # Cargar .env si existe (solo define variables que no esten ya en el entorno).
    _cargar_dotenv_si_existe()

    if args.watch:
        interval = args.interval
        if interval < MIN_INTERVAL:
            print(
                f"[aviso] El intervalo solicitado ({interval} s) es menor que el minimo "
                f"permitido. Se ajusta a {MIN_INTERVAL} s por uso responsable.",
                file=sys.stderr,
            )
            interval = MIN_INTERVAL

        _banner_uso_responsable(interval)
        try:
            while True:
                try:
                    buses = get_buses(args.ruta, args.nombre, args.user_agent)
                    print(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] ruta={args.ruta} "
                          f"nombre={args.nombre}")
                    _imprimir_buses(buses)
                except requests.RequestException as exc:
                    print(f"[error] Fallo la peticion: {exc}", file=sys.stderr)
                time.sleep(interval)
        except KeyboardInterrupt:
            print("\nSaliendo (Ctrl+C). Gracias por el uso responsable.")
            return 0

    # Por defecto: una sola peticion (--once o sin modo).
    try:
        buses = get_buses(args.ruta, args.nombre, args.user_agent)
    except requests.RequestException as exc:
        print(f"[error] Fallo la peticion: {exc}", file=sys.stderr)
        return 1

    _imprimir_buses(buses)
    print("\nJSON crudo:")
    print(json.dumps(buses, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
