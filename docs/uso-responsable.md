# Uso responsable, etica y aspectos legales

Este endpoint es **no oficial** y **no esta documentado** por TransMilenio S.A. ni por los
desarrolladores de la app. El hecho de que sea tecnicamente accesible no significa que cualquier
uso sea apropiado. Esta guia resume como usarlo de forma responsable.

## Respeta la frecuencia natural

La propia app consulta el endpoint aproximadamente **una vez cada ~22 s** por ruta. Esa es la
cadencia que el servidor "espera" para un usuario.

- **Minimo recomendado:** deja al menos **20-30 s** entre consultas por ruta.
- **No martilles el servidor.** Consultar mucho mas rapido no te da datos mas frescos (el GPS de
  los buses no se actualiza mas rapido que eso) y solo genera carga innecesaria.
- El cliente de ejemplo de este repositorio impone un **minimo de 20 s** entre peticiones en modo
  continuo; si pides menos, lo sube a 20 s y avisa.

## No escanees ni fuerces

- **Nada de fuzzing** de parametros, rutas o cabeceras.
- **No barras muchas rutas en paralelo** a alta frecuencia. Si necesitas varias rutas, espacialas
  y reutiliza resultados.
- **No intentes descubrir endpoints** por fuerza bruta. Este proyecto se baso unicamente en
  observacion pasiva (ver [metodologia](metodologia.md)).

## Cachea y comparte

- Si construyes un servicio o panel encima de este endpoint, **cachea** las respuestas y sirve
  desde la cache cuando sea posible.
- Si varios consumidores necesitan los mismos datos, **comparte** una sola fuente cacheada en
  lugar de multiplicar las consultas al servidor original.

## Identificate honestamente

- Si despliegas un servicio publico que use este endpoint, usa un `User-Agent` **honesto** que
  identifique tu proyecto y, si es posible, ofrezca una forma de contacto. No te hagas pasar por
  la app oficial mas alla de lo estrictamente necesario para que el endpoint responda.

## Prefiere los canales oficiales

- Considera **contactar a TransMilenio** para solicitar acceso oficial a los datos en tiempo real.
- Busca **datos abiertos** (por ejemplo feeds **GTFS** / **GTFS-realtime**) cuando esten
  disponibles. Son la via correcta y estable para integraciones serias.

## Cumplimiento legal

- **Terminos de Servicio:** respeta los Terminos de Servicio de la app y de sus servicios
  asociados. Si prohiben el acceso programatico, no lo hagas.
- **Legislacion colombiana:** cumple la normativa aplicable, incluida la **proteccion de datos
  personales (Habeas Data, Ley 1581 de 2012 y normas relacionadas)** si llegas a recolectar y
  almacenar datos.
- **Naturaleza de los datos:** las posiciones que devuelve el endpoint corresponden a **vehiculos
  de servicio publico**, no a personas, por lo que en principio **no son datos personales**. Aun
  asi, actua con responsabilidad: no combines estos datos con otros para inferir informacion sobre
  personas (por ejemplo, conductores) ni los uses con fines que puedan causar daño.

## Divulgacion responsable

- Este proyecto documenta un comportamiento **observable** de una app publica con fines
  educativos. No incluye, ni debe incluir, secretos, credenciales ni identificadores de terceros.
- Si descubres una vulnerabilidad real (no simplemente un endpoint no documentado), practica la
  **divulgacion responsable**: reportala de forma privada al responsable antes de hacerla publica.
- No publiques los identificadores `appid` / `uuid` de ninguna persona. Cada quien debe usar los
  suyos, obtenidos de su propia captura.

## En una frase

Usa esto para aprender y para construir cosas utiles para la comunidad, tratando al servidor y a
los datos con el mismo cuidado con el que querrias que trataran los tuyos.
