MODEUSCHAT - SERVIDOR PYTHON

Prueba local:
1. Instala Python 3.
2. Abre una terminal dentro de esta carpeta.
3. Ejecuta: python server.py
4. Comprueba en el navegador: http://127.0.0.1:8080/health
   Debe responder: MODEUS_OK

Para publicar:
- Sube server.py a un alojamiento que admita procesos Python persistentes.
- Configura la variable PORT si el proveedor lo requiere.
- Necesitas almacenamiento persistente para modeuschat.db.
- Usa HTTPS en producción.
- Copia la URL HTTPS pública y configúrala en el cliente Java.

API:
POST /register  username, password
POST /login     username, password       -> devuelve token
POST /send      token, to, message
GET  /inbox     username, token, after
GET  /users

Reglas:
- Usuario: 3-20 caracteres (letras, números y guion bajo).
- Contraseña: mínimo 8 caracteres.
- Mensaje: máximo 1000 caracteres.

Este es un prototipo inicial. Antes de abrirlo al público necesita límites anti-spam,
moderación/reportes, expiración de sesiones, HTTPS obligatorio y copias de seguridad.
