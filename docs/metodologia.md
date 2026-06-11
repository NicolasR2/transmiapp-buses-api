# Metodologia: como se descubrio el endpoint

Este documento explica, de forma educativa y reproducible, como se identifico el endpoint de
posiciones de buses de la app "TransMi App". El objetivo es que otra persona pueda entender el
proceso y, si lo desea, repetirlo de forma responsable con su propia instalacion de la app.

> **Principio rector:** todo se hizo mediante **observacion pasiva** del trafico que la app genera
> por si sola al usarla con normalidad. **No** se hizo fuzzing, **no** se escanearon endpoints,
> **no** se enviaron peticiones automatizadas ni se genero carga adicional sobre el servidor. El
> analisis se hizo sobre una copia/snapshot de la captura, no consultando el endpoint en vivo.

## Resumen del proceso

1. Emulador Android local (AVD) capaz de obtener root.
2. mitmproxy como proxy de intercepcion local.
3. Certificado de mitmproxy instalado como **CA de sistema** en el emulador.
4. Proxy del emulador apuntando al host de mitmproxy.
5. Captura pasiva del trafico mientras se usa la pantalla de "ubica tu bus".
6. Decodificacion del cuerpo de la respuesta.

## 1. Emulador (AVD) rooteable

Se uso un **Android Virtual Device sin Google Play** (imagen "AOSP"/"Google APIs" sin Play
Store), porque ese tipo de imagen permite obtener root via adb. Las imagenes con Google Play
estan bloqueadas para root.

```bash
# Reiniciar adb como root y montar el sistema en modo escritura
adb root
adb remount
```

El root se necesita para poder instalar un certificado en el **almacen de CAs de sistema** (no
basta el almacen de usuario, porque las apps modernas de Android, por defecto, no confian en CAs
de usuario para trafico HTTPS).

## 2. mitmproxy como proxy local

[mitmproxy](https://mitmproxy.org/) actua como intermediario entre la app y el servidor, lo que
permite ver el trafico HTTPS en claro. Se uso su interfaz web (`mitmweb`):

```bash
mitmweb --listen-port 8080
```

La primera vez, mitmproxy genera su propia CA en `~/.mitmproxy/` (archivos como
`mitmproxy-ca-cert.pem`).

## 3. Instalar el certificado de mitmproxy como CA de sistema

Para que la app confie en el certificado de mitmproxy hay que colocarlo en el almacen de CAs de
**sistema**. El procedimiento depende de la version de Android (API level).

### Android API <= 33 (almacen clasico en `/system`)

El almacen de CAs de sistema vive en `/system/etc/security/cacerts/`. Cada certificado se guarda
con un nombre derivado de su hash de subject (`subject_hash_old`) y extension `.0`.

```bash
# 1. Calcular el nombre de archivo a partir del hash del subject
openssl x509 -inform PEM -subject_hash_old -in mitmproxy-ca-cert.pem | head -1
# -> p.ej. c8750f0d  => el archivo debe llamarse c8750f0d.0

# 2. Empujar el certificado al emulador y copiarlo al almacen de sistema
adb push mitmproxy-ca-cert.pem /data/local/tmp/c8750f0d.0
adb shell su -c "mount -o rw,remount /system"
adb shell su -c "cp /data/local/tmp/c8750f0d.0 /system/etc/security/cacerts/"
adb shell su -c "chmod 644 /system/etc/security/cacerts/c8750f0d.0"
adb reboot
```

### Android API >= 34 (almacen en modulo APEX, requiere bind-mount)

A partir de Android 14 (API 34) el almacen de CAs de sistema dejo de estar en `/system` y pasó al
**modulo APEX** (`com.android.conscrypt`), que es de solo lectura y no se puede modificar copiando
archivos directamente. La tecnica habitual es montar una **copia escribible del almacen por
encima** del original mediante **bind-mount**: se prepara en un directorio temporal una copia de
todos los certificados del sistema mas el de mitmproxy, y luego se hace `mount --bind` de ese
directorio sobre la ruta del almacen en tiempo de ejecucion. Asi el sistema "ve" el certificado
extra sin tocar el modulo APEX de solo lectura. (Existen scripts comunitarios que automatizan este
bind-mount; el detalle exacto varia segun la imagen.)

> En resumen: en API <= 33 basta copiar el `.0` con el `subject_hash_old` en
> `/system/etc/security/cacerts`; en API >= 34 hay que recurrir al metodo de bind-mount sobre el
> almacen del modulo APEX.

## 4. Proxy del emulador hacia mitmproxy

Desde dentro del emulador, el host anfitrion es accesible en la IP especial `10.0.2.2`. Se
configura el proxy del emulador (o se arranca el emulador con la opcion de proxy) apuntando a
mitmproxy:

```bash
# Ejemplo arrancando el emulador con proxy
emulator -avd <nombre_avd> -http-proxy http://10.0.2.2:8080
```

Tambien puede configurarse el proxy en los ajustes de Wi-Fi del emulador apuntando a
`10.0.2.2:8080`.

## 5. Captura pasiva con mitmweb

Con todo en su sitio, se abre la app, se navega a la pantalla de "ubica tu bus" y se selecciona
una ruta (en este caso, "Universidades - 1"). La app, por si sola, empieza a hacer **polling**
periodico al endpoint de buses (~1 peticion cada ~22 s). En `mitmweb` se observan esas peticiones
y sus respuestas, sin que el analista tenga que enviar nada manualmente.

> Importante: la captura es **pasiva**. Solo se observa lo que la app hace de forma natural. No se
> reenvian peticiones (replay), no se modifican parametros (fuzzing) ni se prueban rutas distintas
> de forma automatizada.

## 6. Decodificacion de la respuesta

La respuesta llega como `application/json` comprimido con **gzip**. Inicialmente se sospecho que
podia ser un feed estandar **GTFS-realtime** (protobuf), por lo que se intento decodificar como
protobuf; sin embargo, resulto ser **JSON propietario** (un array plano de objetos-bus), no
GTFS-realtime ni gRPC.

Pasos de decodificacion:

1. Tomar el cuerpo de la respuesta capturada (gzip).
2. Descomprimir con gzip.
3. Parsear como JSON.

La muestra ya decodificada esta en
[`examples/sample_response.json`](../examples/sample_response.json) y el esquema completo en
[`docs/endpoint.md`](endpoint.md).

## Sobre certificate pinning

El host `tmsa-transmiapp-shvpc.uc.r.appspot.com` **no aplica certificate pinning**: con la CA de
mitmproxy instalada en el sistema, el trafico se descifro sin problemas y no fue necesario ningun
bypass adicional (no se requirio Frida ni objection). Los unicos fallos de handshake TLS en la
captura fueron de hosts de ruido ajenos a la app (anuncios, imagenes de otras apps), irrelevantes
para el feed de buses.

## Nota sobre identificadores (appid / uuid)

Las cabeceras `appid` y `uuid` son identificadores propios de cada instalacion. **No se incluyen
en este repositorio.** Si reproduces este proceso, los veras en tu propia captura: trata los tuyos
como datos privados y nunca publiques ni reutilices los de otra persona.
