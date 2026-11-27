MODEUSCHAT - PREPARAR JAR DESDE ANDROID
=======================================

IMPORTANTE
- El proyecto conserva el archivo ModeusChat.java original.
- COMPILAR.py NO contiene un compilador Java ME. Python solo automatiza los pasos.
- Para crear un JAR real hacen falta JDK + Java ME SDK/WTK compatible con CLDC 1.0 y MIDP 2.0.
- En Android, lo mas practico es editar/guardar este ZIP en el telefono y compilar en un entorno remoto que tenga ese SDK. Termux por si solo no incluye las APIs Java ME ni preverifier.

ARCHIVOS
- src/ModeusChat.java: codigo original.
- src/OnlineClient.java: cliente HTTP de ejemplo, aun no conectado a la interfaz original.
- server/server.py: servidor de prueba, no publicado en Internet.
- COMPILAR.py: script que genera dist/ModeusChat.jar y dist/ModeusChat.jad cuando encuentra el SDK configurado.
- res/: coloca aqui fondo.png y modeus.png si tienes las imagenes originales.

PARA COMPILAR EN UN ENTORNO CON EL SDK
1. Instala un JDK compatible y un Java ME SDK/WTK con CLDC 1.0 + MIDP 2.0.
2. Define la variable J2ME_HOME con la carpeta raiz del SDK.
3. Asegura que javac y jar esten en PATH.
4. Ejecuta: python COMPILAR.py
5. Si termina correctamente, recoge dist/ModeusChat.jar y dist/ModeusChat.jad.

DESDE ANDROID
1. Descarga y extrae el ZIP con un gestor de archivos.
2. Puedes editar los .java desde Android.
3. Para compilar, abre el proyecto en un compilador remoto/PC que tenga el SDK Java ME y ejecuta COMPILAR.py.
4. No cambies CLDC/MIDP: el objetivo es CLDC 1.0 / MIDP 2.0.

ESTADO REAL DEL CHAT ONLINE
El servidor incluido es solo una base de pruebas. OnlineClient.java todavia no esta integrado en las pantallas de ModeusChat.java, y el servidor no esta alojado/publicado. Este ZIP NO es todavia una version online funcional ni contiene un JAR compilado.
