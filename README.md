# TransMi App - API no oficial de buses en tiempo real

Documentacion y cliente de referencia, de uso responsable, del endpoint no documentado que la
aplicacion "TransMi App" (TransMilenio, Bogota) usa para obtener la posicion en vivo de los buses
de una ruta. Pensado con fines educativos, de investigacion y de civic-tech.

---

> ## Aviso importante
>
> - Este es un proyecto **NO oficial** y **sin ninguna afiliacion** con TransMilenio S.A. ni con
>   los desarrolladores de la app.
> - Tiene **fines unicamente educativos y de investigacion**. Documenta el comportamiento
>   observable de una aplicacion publica.
> - El endpoint descrito **no esta documentado** por el proveedor: puede cambiar, requerir
>   autenticacion nueva o dejar de funcionar en cualquier momento, sin previo aviso.
> - Se entrega **sin garantia de ningun tipo**. Usalo **bajo tu propia responsabilidad** y
>   cumpliendo siempre las leyes aplicables, los Terminos de Servicio de la app y la normativa
>   colombiana de proteccion de datos.
> - La informacion se obtuvo mediante **observacion pasiva** del trafico que la propia app genera
>   (sin fuzzing, sin escaneo, sin generar carga adicional sobre el servidor).

---

## Que es esto (en palabras simples)

La app TransMi App tiene una pantalla de "ubica tu bus": eliges una ruta y ves, sobre un mapa,
los buses que estan circulando en ese momento.

Detras de esa pantalla, la app le pregunta a un servidor: "para la ruta numero X llamada Y,
dame los buses que estan rodando ahora mismo". El servidor responde con una lista de buses y,
por cada uno, su posicion GPS, hacia donde apunta (rumbo) y la hora de su ultimo reporte.

Este repositorio documenta **esa pregunta y esa respuesta**: como se llama el servidor, que se
le envia y que devuelve, para que cualquier persona (o cualquier agente/LLM) pueda entenderlo y
reutilizarlo de forma responsable.

## Resumen tecnico

| Aspecto | Valor |
|---|---|
| Metodo | `POST` |
| URL | `https://tmsa-transmiapp-shvpc.uc.r.appspot.com/buses` |
| Backend | Google App Engine (`tmsa` = TransMilenio S.A.) |
| Body de ejemplo | `{"ruta":"1","Nombre":"Universidades"}` |
| Formato de respuesta | JSON (array de objetos-bus), comprimido con gzip |
| Autenticacion | Sin Authorization/Cookie/Bearer; solo cabeceras `appid` y `uuid` (identificadores) |
| Cadencia natural de la app | ~1 peticion cada ~22 s (rango observado 20-25 s) |
| Certificate pinning | No (en este host) |

> El array de buses devuelto contiene **posiciones de vehiculos de servicio publico**, que no son
> datos personales. Aun asi, se pide tratarlos con responsabilidad (ver uso responsable).

## Inicio rapido

1. Clona el repositorio:

   ```bash
   git clone https://github.com/NicolasR2/transmiapp-buses-api.git
   cd transmiapp-buses-api
   ```

2. Instala las dependencias:

   ```bash
   pip install -r requirements.txt
   ```

3. Copia la plantilla de variables de entorno y rellena tus **propios** identificadores:

   ```bash
   cp .env.example .env
   ```

   Edita `.env` y coloca tus valores de `TRANSMIAPP_APPID` y `TRANSMIAPP_UUID`. Estos
   identificadores **no se incluyen** en este repositorio: son tuyos y los obtienes capturando
   tu propio trafico (ver [docs/metodologia.md](docs/metodologia.md)). Nunca uses ni publiques
   los de otra persona.

4. Haz una unica consulta de ejemplo:

   ```bash
   python examples/client.py --ruta 1 --nombre Universidades --once
   ```

## Uso responsable

Resumen (detalle completo en [docs/uso-responsable.md](docs/uso-responsable.md)):

- **Respeta la cadencia natural.** No consultes mas rapido que la propia app: deja al menos
  ~20-30 s entre peticiones por ruta. El cliente de ejemplo impone un minimo de 20 s.
- **No escanees ni fuerces.** Nada de fuzzing, ni de barrer muchas rutas en paralelo a alta
  frecuencia, ni de generar carga innecesaria.
- **Cachea y comparte.** Si construyes algo encima, guarda y reutiliza los datos para no
  multiplicar las consultas al servidor.
- **Prefiere los canales oficiales.** Considera contactar a TransMilenio para acceso oficial o
  usar datos abiertos (GTFS) cuando esten disponibles.
- **Cumple los ToS y la ley.** Respeta los Terminos de Servicio de la app y la legislacion
  colombiana, incluida la proteccion de datos (Habeas Data) si almacenas informacion.

## Como se descubrio

Resumen (detalle reproducible en [docs/metodologia.md](docs/metodologia.md)):

Se uso un **emulador Android local** con un **proxy de intercepcion (mitmproxy)** y el
**certificado del proxy instalado como CA de sistema**, de modo que se pudiera observar el
trafico HTTPS que la app genera por si misma. Toda la informacion proviene de la **observacion
pasiva** de ese trafico legitimo: en ningun momento se hizo fuzzing, escaneo de endpoints ni se
genero carga adicional sobre el servidor.

## Estructura del repositorio

```
transmiapp-buses-api/
├── README.md                     Esta guia (pieza central del proyecto)
├── LICENSE                       Licencia MIT
├── requirements.txt              Dependencias de Python (requests)
├── .env.example                  Plantilla de variables de entorno (appid/uuid vacios)
├── .gitignore                    Ignora .env, secretos, capturas y artefactos
├── docs/
│   ├── endpoint.md               Referencia tecnica completa del endpoint
│   ├── metodologia.md            Como se descubrio (reproducible, educativo)
│   ├── uso-responsable.md        Etica, frecuencia recomendada y aspectos legales
│   └── openapi.yaml              Especificacion OpenAPI 3.0 (legible por maquinas/agentes)
└── examples/
    ├── client.py                 Cliente Python de referencia (educado, comentado)
    └── sample_response.json      Muestra real decodificada de la respuesta (buses publicos)
```

## Para agentes / integraciones

Si eres un agente, una herramienta o un LLM y quieres integrar este endpoint, usa las fuentes
estructuradas:

- [`docs/openapi.yaml`](docs/openapi.yaml) - especificacion OpenAPI 3.0 lista para consumir.
- [`docs/endpoint.md`](docs/endpoint.md) - referencia con esquemas de request y respuesta.
- [`examples/sample_response.json`](examples/sample_response.json) - ejemplo real de respuesta.

Respeta siempre la cadencia recomendada (>= 20-30 s entre consultas por ruta) y las pautas de
[uso responsable](docs/uso-responsable.md).

## Licencia

Distribuido bajo licencia [MIT](LICENSE).
