# Referencia tecnica del endpoint

Documentacion no oficial del endpoint de posiciones de buses en tiempo real usado por la app
"TransMi App" (TransMilenio, Bogota). Obtenida por observacion pasiva del trafico de la app.

> Este endpoint no esta documentado por el proveedor y puede cambiar o dejar de funcionar en
> cualquier momento. Ver el aviso del [README](../README.md).

## Resumen

| Aspecto | Valor |
|---|---|
| Metodo | `POST` |
| URL | `https://tmsa-transmiapp-shvpc.uc.r.appspot.com/buses` |
| Host | `tmsa-transmiapp-shvpc.uc.r.appspot.com` (Google App Engine) |
| Content-Type (request) | `application/json; charset=UTF-8` |
| Content-Type (respuesta) | `application/json` |
| Compresion respuesta | `gzip` |
| Autenticacion | No hay tokens/cookies; solo identificadores `appid` y `uuid` |
| Certificate pinning | No (en este host) |

## Headers del request

| Header | Valor de ejemplo | Descripcion |
|---|---|---|
| `content-type` | `application/json; charset=UTF-8` | Tipo del cuerpo enviado. |
| `version` | `2.9.5` | Version de la app cliente. |
| `user-agent` | `okhttp/4.12.0` | Cliente HTTP de Android (OkHttp). Puedes usar uno honesto propio. |
| `accept-encoding` | `gzip` | El cliente acepta respuesta comprimida con gzip. |
| `appid` | *(provisto por el usuario; obten el tuyo)* | Identificador de aplicacion. **No se publica.** Captura tu propio trafico para obtenerlo (ver [metodologia](metodologia.md)). |
| `uuid` | *(provisto por el usuario; obten el tuyo)* | Identificador de instalacion/dispositivo. **No se publica.** Igual que arriba. |

No se observaron cabeceras `Authorization`, `Cookie` ni tokens `Bearer`. Las cabeceras `appid` y
`uuid` parecen actuar como identificadores estables de la instalacion; trata los tuyos como datos
privados y no los compartas.

## Esquema del request body

JSON con dos campos:

| Campo | Tipo | Requerido | Descripcion |
|---|---|---|---|
| `ruta` | string | si | Numero de servicio de la ruta. Ejemplo: `"1"` para "Universidades - 1". |
| `Nombre` | string | si | Nombre del destino/ruta. Ejemplo: `"Universidades"`. |

> Nota: la clave `Nombre` empieza por mayuscula tal como la envia la app. `ruta` es minuscula.

## Esquema de la respuesta

`200 OK` con un **array** de objetos-bus (uno por vehiculo actualmente en servicio en la ruta
consultada). El cuerpo viene comprimido con gzip; la mayoria de clientes HTTP lo descomprimen de
forma automatica.

Campos de cada objeto-bus:

| Campo | Tipo | Significado |
|---|---|---|
| `id` | string | Identificador interno del vehiculo. |
| `route_id` | number (entero) | Id numerico interno de la ruta (p.ej. `11231` para "Universidades - 1"). Distinto del numero publico de la ruta. |
| `latitude` | number | Latitud GPS en grados decimales (zona Bogota). |
| `longitude` | number | Longitud GPS en grados decimales (zona Bogota). |
| `label` | string | Etiqueta/matricula visible del bus (p.ej. `E0305`). |
| `lasttime` | string | Hora del ultimo reporte GPS, formato `hh:mm:ss AM/PM`. |
| `ruta_extraida` | string | Numero de servicio de la ruta (coincide con `ruta` del request). |
| `destino_limpio` | string | Destino/nombre de la ruta (coincide con `Nombre` del request). |
| `posicion` | number | Avance del vehiculo a lo largo del recorrido, en metros aproximados. |
| `angulo` | number | Rumbo/heading en grados (0-359). |
| `nombre_sistema` | string | Nombre del sistema, p.ej. `"TransMilenio"`. |

## Ejemplo de request

```http
POST /buses HTTP/1.1
Host: tmsa-transmiapp-shvpc.uc.r.appspot.com
content-type: application/json; charset=UTF-8
version: 2.9.5
user-agent: okhttp/4.12.0
accept-encoding: gzip
appid: <tu-appid>
uuid: <tu-uuid>

{"ruta":"1","Nombre":"Universidades"}
```

## Ejemplo de respuesta (recortado)

```json
[
  {
    "id": "7305",
    "route_id": 11231,
    "latitude": 4.676548575253575,
    "longitude": -74.11823253771149,
    "label": "E0305",
    "lasttime": "03:16:48 PM",
    "ruta_extraida": "1",
    "destino_limpio": "Universidades",
    "posicion": 576,
    "angulo": 147,
    "nombre_sistema": "TransMilenio"
  },
  {
    "id": "7026",
    "route_id": 11231,
    "latitude": 4.66420929049902,
    "longitude": -74.11025134514743,
    "label": "E0026",
    "lasttime": "03:16:44 PM",
    "ruta_extraida": "1",
    "destino_limpio": "Universidades",
    "posicion": 2210,
    "angulo": 146,
    "nombre_sistema": "TransMilenio"
  }
]
```

La respuesta completa de ejemplo (5 vehiculos) esta en
[`examples/sample_response.json`](../examples/sample_response.json).

## Notas

- **gzip:** la respuesta llega comprimida (`accept-encoding: gzip`). Librerias como `requests`
  (Python) la descomprimen automaticamente; con otras herramientas puede que tengas que
  descomprimir manualmente.
- **`route_id` interno vs numero publico:** el `route_id` (p.ej. `11231`) es un identificador
  interno del backend, no el numero que ves en la calle. El numero publico de la ruta es el que
  va en el request (`ruta`) y se refleja en `ruta_extraida`.
- **Hosts secundarios (contexto, no son posiciones en vivo):**
  - `api.buscador-rutas.transmilenio.gov.co` - metadatos y trazado de rutas (informacion
    estatica), no posiciones de buses.
  - `*.maasapp.co` (p.ej. `api.viacore.maasapp.co`, `maps.viacore.maasapp.co`,
    `planner.maasapp.co`) - planificador de viajes y tiles de mapa. No son posiciones de buses.
