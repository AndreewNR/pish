from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import sqlite3
from flask_socketio import SocketIO, emit
from email.mime.text import MIMEText
import random
import requests
from flask import session
from flask_session import Session

app = Flask(__name__)
app.secret_key = "supersecretkey"  # Cambia esto en producción
socketio = SocketIO(app)  # Inicializa WebSocket
# Lista de usuarios conectados
usuarios_conectados = []

# Configuración de Flask-Session
app.config['SESSION_TYPE'] = 'filesystem'  # Almacenamiento en el sistema de archivos
Session(app)

# Inicializa Flask-SocketIO sin gestionar la sesión
socketio = SocketIO(app, manage_session=False)
# Diccionario global para manejar sesiones por SID (ID de conexión)
user_sessions = {}

# Lista de imágenes del presentador
imagenes_presentador = [
    {"id": 1, "url": "/static/img/presentador1.png", "descripcion": "Imagen del Presentador 1"},
    {"id": 2, "url": "/static/img/presentador2.png", "descripcion": "Imagen del Presentador 2"},
    {"id": 3, "url": "/static/img/presentador3.png", "descripcion": "Imagen del Presentador 2"},
    {"id": 4, "url": "/static/img/presentador4.png", "descripcion": "Imagen del Presentador 2"},
    {"id": 5, "url": "/static/img/presentador5.png", "descripcion": "Imagen del Presentador 2"},
    {"id": 6, "url": "/static/img/presentador6.png", "descripcion": "Imagen del Presentador 2"},
    {"id": 7, "url": "/static/img/presentador7.png", "descripcion": "Imagen del Presentador 2"},
    {"id": 8, "url": "/static/img/presentador8.png", "descripcion": "Imagen del Presentador 2"},
    {"id": 9, "url": "/static/img/presentador9.png", "descripcion": "Imagen del Presentador 2"},
]
opciones_por_imagen = {
    1: [  # Opciones para Presentador 1
        {"id": 101, "url": "/static/img/errores/opcion1.png", "descripcion": "Relacionado con Presentador 1"},
        {"id": 102, "url": "/static/img/errores/opcion12.png", "descripcion": "Relacionado con Presentador 1"},
        {"id": 103, "url": "/static/img/opcion101.png", "descripcion": "Relacionado con Presentador 1"},
        {"id": 104, "url": "/static/img/errores/opcion16.png", "descripcion": "Relacionado con Presentador 1"},
        {"id": 105, "url": "/static/img/errores/opcion5.png", "descripcion": "Relacionado con Presentador 1"},
        {"id": 106, "url": "/static/img/opcion102.png", "descripcion": "Relacionado con Presentador 1"},
        {"id": 107, "url": "/static/img/opcion103.png", "descripcion": "Relacionado con Presentador 1"},
        {"id": 108, "url": "/static/img/errores/opcion6.png", "descripcion": "Relacionado con Presentador 1"},
        {"id": 109, "url": "/static/img/errores/opcion7.png", "descripcion": "Relacionado con Presentador 1"},
    ],
    2: [  # Opciones para Presentador 2
        {"id": 201, "url": "/static/img/opcion104.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 202, "url": "/static/img/errores/opcion17.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 203, "url": "/static/img/errores/opcion5.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 204, "url": "/static/img/opcion105.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 205, "url": "/static/img/opcion106.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 206, "url": "/static/img/errores/opcion9.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 207, "url": "/static/img/errores/opcion10.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 208, "url": "/static/img/errores/opcion15.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 209, "url": "/static/img/errores/opcion7.png", "descripcion": "Relacionado con Presentador 2"},        
    ],
    3: [  # Opciones para Presentador 3
        {"id": 301, "url": "/static/img/errores/opcion1.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 302, "url": "/static/img/errores/opcion13.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 303, "url": "/static/img/errores/opcion12.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 304, "url": "/static/img/errores/opcion10.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 305, "url": "/static/img/opcion107.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 306, "url": "/static/img/errores/opcion8.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 307, "url": "/static/img/errores/opcion9.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 308, "url": "/static/img/opcion108.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 309, "url": "/static/img/opcion109.png", "descripcion": "Relacionado con Presentador 2"},        
    ],
    4: [  # Opciones para Presentador 4
        {"id": 401, "url": "/static/img/opcion110.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 402, "url": "/static/img/opcion111.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 403, "url": "/static/img/errores/opcion1.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 404, "url": "/static/img/errores/opcion5.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 405, "url": "/static/img/errores/opcion11.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 406, "url": "/static/img/opcion112.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 407, "url": "/static/img/errores/opcion12.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 408, "url": "/static/img/errores/opcion8.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 409, "url": "/static/img/errores/opcion7.png", "descripcion": "Relacionado con Presentador 2"},        
    ],
    5: [  # Opciones para Presentador 5
        {"id": 501, "url": "/static/img/errores/opcion11.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 502, "url": "/static/img/errores/opcion12.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 503, "url": "/static/img/errores/opcion13.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 504, "url": "/static/img/opcion113.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 505, "url": "/static/img/errores/opcion15.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 506, "url": "/static/img/errores/opcion16.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 507, "url": "/static/img/opcion114.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 508, "url": "/static/img/errores/opcion17.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 509, "url": "/static/img/opcion115.png", "descripcion": "Relacionado con Presentador 2"},        
    ],    
    6: [  # Opciones para Presentador 6
        {"id": 601, "url": "/static/img/errores/opcion1.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 602, "url": "/static/img/opcion116.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 603, "url": "/static/img/opcion117.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 604, "url": "/static/img/errores/opcion5.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 605, "url": "/static/img/errores/opcion6.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 606, "url": "/static/img/opcion118.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 607, "url": "/static/img/errores/opcion7.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 608, "url": "/static/img/errores/opcion8.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 609, "url": "/static/img/errores/opcion9.png", "descripcion": "Relacionado con Presentador 2"},        
    ],    
    7: [  # Opciones para Presentador 7
        {"id": 701, "url": "/static/img/opcion119.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 702, "url": "/static/img/errores/opcion11.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 703, "url": "/static/img/opcion120.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 704, "url": "/static/img/errores/opcion12.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 705, "url": "/static/img/errores/opcion13.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 706, "url": "/static/img/errores/opcion14.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 707, "url": "/static/img/errores/opcion15.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 708, "url": "/static/img/errores/opcion16.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 709, "url": "/static/img/opcion121.png", "descripcion": "Relacionado con Presentador 2"},        
    ],   
    8: [  # Opciones para Presentador 8
        {"id": 801, "url": "/static/img/opcion122.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 802, "url": "/static/img/errores/opcion17.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 803, "url": "/static/img/opcion123.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 804, "url": "/static/img/errores/opcion16.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 805, "url": "/static/img/opcion124.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 806, "url": "/static/img/errores/opcion15.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 807, "url": "/static/img/errores/opcion14.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 808, "url": "/static/img/errores/opcion13.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 809, "url": "/static/img/errores/opcion12.png", "descripcion": "Relacionado con Presentador 2"},        
    ],   
    9: [  # Opciones para Presentador 9
        {"id": 901, "url": "/static/img/errores/opcion1.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 902, "url": "/static/img/errores/opcion5.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 903, "url": "/static/img/opcion125.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 904, "url": "/static/img/errores/opcion6.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 905, "url": "/static/img/errores/opcion7.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 906, "url": "/static/img/opcion126.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 907, "url": "/static/img/opcion127.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 908, "url": "/static/img/errores/opcion8.png", "descripcion": "Relacionado con Presentador 2"},
        {"id": 909, "url": "/static/img/errores/opcion9.png", "descripcion": "Relacionado con Presentador 2"},        
    ],       
}

# Respuestas correctas para cada imagen del presentador
respuestas_correctas = {
    1: [103, 106, 107],  # Opciones correctas para Presentador 1
    2: [201, 204, 205],  # Opciones correctas para Presentador 2
    3: [305, 308, 309],  # Opciones correctas para Presentador 2
    4: [401, 406, 402],  # Opciones correctas para Presentador 2
    5: [504, 507, 509],  # Opciones correctas para Presentador 2
    6: [603, 602, 606],  # Opciones correctas para Presentador 2
    7: [701, 703, 709],  # Opciones correctas para Presentador 2
    8: [801, 805, 803],  # Opciones correctas para Presentador 2
    9: [903, 906, 907],  # Opciones correctas para Presentador 2
}

@socketio.on("connect")
def on_connect():
    """
    Maneja la conexión de usuarios al servidor WebSocket.
    Evita que usuarios no autenticados aparezcan como 'Anónimo'.
    """
    user = session.get("user")

    if not user:
        print(f"⚠ Conexión rechazada para {request.sid} - Usuario no autenticado")
        return  # No permite conexiones sin autenticación

    correo = user.get("correo")
    apellido = user.get("apellido")
    nombre = user.get("nombre")

    if not correo or not nombre:
        print(f"⚠ Conexión rechazada para {request.sid} - Datos de usuario incompletos")
        return

    # Verificar si el usuario ya está conectado
    existing_user = next(
        (sid for sid, data in user_sessions.items() if data["correo"] == correo),
        None
    )

    if existing_user:
        print(f"🔄 Actualizando sesión de usuario existente: {nombre} ({correo})")
        user_sessions[request.sid] = user_sessions.pop(existing_user)
    else:
        print(f"✅ Usuario conectado: {nombre} ({request.sid})")
        user_sessions[request.sid] = {
            "nombre": nombre,
            "apellido":apellido,
            "correo": correo,
            "intentos_restantes": 3,
            "imagen_actual": None,
            "opciones_seleccionadas": [],
            "puntos": 0,
        }

    actualizar_lista_usuarios()

@socketio.on("disconnect")
def on_disconnect():
    # Eliminar los datos del usuario al desconectarse
    if request.sid in user_sessions:
        disconnected_user = user_sessions.pop(request.sid)
        print(f"Usuario desconectado: {disconnected_user['nombre']} ({request.sid})")

    # Actualizar la lista de usuarios conectados
    actualizar_lista_usuarios()

def actualizar_lista_usuarios():
    """
    Actualiza la lista de usuarios conectados y emite la lista a todos los clientes.
    """
    usuarios = [
        {"nombre": data["nombre"], "puntos": data["puntos"]}
        for sid, data in user_sessions.items()
        if data["correo"] != "presentador@phishbingo.com"  # Excluir al presentador
    ]
    emit("actualizar_usuarios", {"usuarios": usuarios}, broadcast=True)

@socketio.on("marcar_casilla")
def marcar_casilla(data):
    """
    Valida las casillas marcadas por el usuario basándose en la imagen actual del presentador.
    """
    imagen_id = data.get("imagen_id")  # ID de la imagen mostrada por el presentador
    casillas_marcadas = data.get("casillas")  # IDs de las casillas marcadas por el usuario

    # Obtener las respuestas correctas para la imagen actual
    correctas = respuestas_correctas.get(imagen_id, [])

    # Validar las casillas marcadas contra las respuestas correctas
    aciertos = [casilla for casilla in casillas_marcadas if casilla in correctas]
    errores = [casilla for casilla in casillas_marcadas if casilla not in correctas]

    # Enviar el resultado de la validación al cliente
    emit("resultado", {
        "aciertos": len(aciertos),
        "errores": len(errores),
        "total_correctas": len(correctas),
        "correctas": correctas,
        "seleccionadas": casillas_marcadas,
    }, room=request.sid)

# Crear la base de datos local
def init_db():
    conn = sqlite3.connect('phishbingo.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            apellido TEXT NOT NULL,
            correo TEXT NOT NULL UNIQUE
        )
    ''')
    conn.commit()
    conn.close()

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        nombre = request.form.get("nombre")
        apellido = request.form.get("apellido")
        correo = request.form.get("correo")

        if not (nombre and apellido and correo):
            return render_template("index.html", error="Todos los campos son obligatorios.")

        # Verificar si el correo ya está registrado
        conn = sqlite3.connect('phishbingo.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE correo = ?", (correo,))
        user = cursor.fetchone()

        if user:
            # Si el usuario ya existe, iniciar sesión automáticamente
            session["user"] = {"nombre": user[1], "apellido": user[2], "correo": user[3]}
        else:
            # Si el usuario no existe, registrarlo en la base de datos
            cursor.execute("INSERT INTO users (nombre, apellido, correo) VALUES (?, ?, ?)",
                           (nombre, apellido, correo))
            conn.commit()
            session["user"] = {"nombre": nombre, "apellido": apellido, "correo": correo}

        conn.close()
        # Redirigir directamente al juego después de registrarse o iniciar sesión
        return redirect(url_for("game"))

    return render_template("index.html")

@app.route("/game")
def game():
    user = session.get("user")
    if not user:
        return redirect(url_for("index"))  # Redirigir al inicio si no hay usuario

    # Inicializar valores de la sesión si no están definidos
    if "intentos_restantes" not in session:
        session["intentos_restantes"] = 3
    if "imagen_actual" not in session:
        session["imagen_actual"] = None
    if "opciones_seleccionadas" not in session:
        session["opciones_seleccionadas"] = []

    return render_template("game.html", user=user)

@socketio.on("imagen_seleccionada")
def imagen_seleccionada(data):
    """
    El presentador selecciona una imagen y esta se envía a todos los jugadores.
    """
    imagen_id = data.get("imagen_id")
    print(f"Imagen seleccionada por el presentador: {imagen_id}")
    imagen = next((img for img in imagenes_presentador if img["id"] == imagen_id), None)

    if imagen:
        # Reinicia valores para todos los usuarios en este juego
        for sid in user_sessions:
            user_sessions[sid]["imagen_actual"] = imagen_id
            user_sessions[sid]["intentos_restantes"] = 3
            user_sessions[sid]["opciones_seleccionadas"] = []

        # Configura el tablero con opciones para la imagen seleccionada
        opciones = opciones_por_imagen.get(imagen_id, [])
        tablero = opciones[:9]
        correctas_tablero = [opcion["id"] for opcion in tablero if opcion["id"] in respuestas_correctas[imagen_id]]

        print(f"Opciones enviadas: {tablero}")
        print(f"Respuestas correctas: {correctas_tablero}")

        # Emitir los datos a todos los jugadores
        emit(
            "mostrar_imagen_y_tablero",
            {
                "imagen": {"id": imagen_id, "url": imagen["url"]},
                "tablero": tablero,
                "intentos_restantes": 3,  # Inicializar intentos
            },
            broadcast=True,  # Aseguramos que el evento se envíe a todos
        )
    else:
        print(f"Error: Imagen con ID {imagen_id} no encontrada.")

@socketio.on("validar_opcion")
def validar_opcion(data):
    """
    Maneja la validación de una opción seleccionada por un usuario.
    """
    opcion_id = data.get("opcion_id")
    user_data = user_sessions.get(request.sid)

    if user_data:
        imagen_actual = user_data["imagen_actual"]
        intentos_restantes = user_data["intentos_restantes"]
        opciones_seleccionadas = user_data["opciones_seleccionadas"]

        # Asegurarse de que las claves 'correctas' e 'incorrectas' existen en la sesión del usuario
        if "correctas" not in user_data:
            user_data["correctas"] = 0
        if "incorrectas" not in user_data:
            user_data["incorrectas"] = 0

        correctas_tablero = respuestas_correctas.get(imagen_actual, [])

        if opcion_id in opciones_seleccionadas:
            emit("resultado_opcion", {
                "opcion_id": opcion_id,
                "correcto": False,
                "mensaje": "Esta opción ya fue seleccionada.",
                "intentos_restantes": intentos_restantes,
            }, room=request.sid)
            return

        if opcion_id in correctas_tablero:
            opciones_seleccionadas.append(opcion_id)
            user_data["puntos"] += 30  # Sumar puntos por respuesta correcta
            user_data["correctas"] += 1  # Contar una respuesta correcta
            emit("resultado_opcion", {
                "opcion_id": opcion_id,
                "correcto": True,
                "mensaje": "¡Correcto!",
                "intentos_restantes": intentos_restantes,
            }, room=request.sid)

            # Emitir puntajes actualizados
            actualizar_lista_usuarios()

            if set(opciones_seleccionadas) == set(correctas_tablero):
                emit("victoria", {"mensaje": "¡Todas las respuestas correctas seleccionadas!"}, room=request.sid)
        else:
            user_data["intentos_restantes"] -= 1
            user_data["puntos"] -= 10  # Restar puntos por respuesta incorrecta
            user_data["incorrectas"] += 1  # Contar una respuesta incorrecta

            if user_data["intentos_restantes"] <= 0:
                emit("intentos_agotados", {
                    "mensaje": "No quedan más intentos.",
                    "correctas": correctas_tablero,
                }, room=request.sid)
            else:
                emit("resultado_opcion", {
                    "opcion_id": opcion_id,
                    "correcto": False,
                    "mensaje": f"Incorrecto. Te quedan {user_data['intentos_restantes']} intentos.",
                    "intentos_restantes": user_data["intentos_restantes"],
                }, room=request.sid)

            # Emitir puntajes actualizados
            actualizar_lista_usuarios()

@app.route("/login", methods=["POST"])
def login():
    correo = request.form.get("correo")

    # Verificar si el correo está registrado
    conn = sqlite3.connect('phishbingo.db')
    cursor = conn.cursor()
    cursor.execute("SELECT nombre, apellido FROM users WHERE correo = ?", (correo,))
    user = cursor.fetchone()
    conn.close()

    if user:
        # Guardar los datos del usuario en la sesión
        session["user"] = {"nombre": user[0], "apellido": user[1], "correo": correo}
        session["intentos_restantes"] = 3  # Inicializa los intentos restantes
        session["imagen_actual"] = None  # Reinicia la imagen actual
        session["opciones_seleccionadas"] = []  # Limpia las opciones seleccionadas
        return redirect(url_for("game"))  # Redirigir al juego
    else:
        # Si el correo no está registrado, mostrar un error
        return render_template("index.html", login_error="El correo no está registrado.")

@socketio.on("usuario_conectado")
def usuario_conectado(data):
    """
    Maneja la conexión de nuevos usuarios.
    """
    nombre_usuario = data.get("nombre_usuario")
    if nombre_usuario not in usuarios_conectados:
        usuarios_conectados.append(nombre_usuario)
    # Notificar a todos los clientes la lista actualizada de usuarios conectados
    emit("actualizar_usuarios", {"usuarios": usuarios_conectados}, broadcast=True)

# WebSocket: Cuando un usuario se desconecta
@socketio.on("disconnect")
def usuario_desconectado():
    """
    Maneja la desconexión de usuarios.
    """
    # Eliminar al usuario de la lista de conectados
    if "user" in session and session["user"]["nombre"] in usuarios_conectados:
        usuarios_conectados.remove(session["user"]["nombre"])
    # Notificar a todos los clientes la lista actualizada
    emit("actualizar_usuarios", {"usuarios": usuarios_conectados}, broadcast=True)

@socketio.on("mostrar_imagen_y_tablero")
def iniciar_juego(data):
    """
    Configura el tablero y los intentos para cada usuario de forma independiente.
    """
    imagen_id = data.get("imagen_id")
    session["intentos_restantes"] = 3  # Inicializar intentos restantes para el usuario
    session["opciones_seleccionadas"] = []  # Limpiar selecciones anteriores
    session["imagen_actual"] = imagen_id

    # Generar tablero para este usuario basado en la imagen seleccionada
    opciones = opciones_por_imagen.get(imagen_id, [])
    random.shuffle(opciones)
    tablero = opciones[:9]  # Limitar a 9 opciones

    session["tablero"] = [opcion["id"] for opcion in tablero]  # Guardar IDs de opciones
    emit("mostrar_imagen_y_tablero", {"imagen": {"id": imagen_id, "url": imagen_id}, "tablero": tablero}, room=request.sid)

@app.route("/presentador")
def presentador():
    """
    Página del presentador. Si no está autenticado, muestra el modal de autenticación.
    """
    if not session.get("presentador"):
        return render_template("presentador.html", mostrar_modal=True)  # Muestra modal de login

    return render_template("presentador.html", imagenes=imagenes_presentador)

@app.route("/autenticar_presentador", methods=["POST"])
def autenticar_presentador():
    """
    Autentica al presentador con usuario y contraseña.
    """
    data = request.get_json()
    usuario = data.get("username")
    password = data.get("password")

    if usuario == "admin" and password == "123":
        session["presentador"] = True
        return jsonify({"success": True})

    return jsonify({"success": False})

@app.route("/verificar_presentador")
def verificar_presentador():
    """
    Verifica si el presentador está autenticado.
    """
    return jsonify({"autenticado": session.get("presentador", False)})

@app.route("/login_presentador", methods=["POST"])
def login_presentador():
    """
    Autenticación del presentador con usuario y contraseña.
    """
    usuario = request.form.get("usuario")
    contrasena = request.form.get("contrasena")

    if usuario == "admin" and contrasena == "123":  # Cambia esto en producción
        session["presentador"] = True
        session.permanent = True  # Asegura que la sesión persista
        return jsonify({"success": True})
    
    return jsonify({"error": "Credenciales incorrectas"}), 403

@socketio.on("finalizar_juego")
def finalizar_juego():
    """
    Recopila estadísticas de los jugadores y habilita la vista de resultados.
    """
    if not session.get("presentador"):
        return  # Solo el presentador puede finalizar el juego

    session["presentador_acceso"] = True  # Guarda el acceso correctamente

    # Ordenar jugadores de mayor a menor puntaje
    estadisticas = sorted(
        [{"nombre": data["nombre"], "puntos": data["puntos"]} for sid, data in user_sessions.items()],
        key=lambda x: x["puntos"],
        reverse=True
    )

    # Emitir estadísticas a todos los jugadores
    emit("estadisticas", {"estadisticas": estadisticas}, broadcast=True)

@app.route("/resultados")
def resultados():
    """
    Página de resultados accesible solo si el presentador activó el acceso.
    """
    if not session.get("presentador_acceso"):
        return redirect(url_for("index"))  # Bloquea acceso manual si no está permitido

    # Obtener estadísticas de los jugadores
    usuarios = [
        {"nombre": data["nombre"], "puntos": data["puntos"], "intentos_restantes": data["intentos_restantes"]}
        for sid, data in user_sessions.items()
    ]

    # Ordenar de mayor a menor puntaje
    clasificacion = sorted(usuarios, key=lambda x: x["puntos"], reverse=True)

    # Top 3 jugadores
    top_3 = clasificacion[:3] if len(clasificacion) >= 3 else clasificacion

    # % de jugadores con más del 50% de errores
    total_usuarios = len(usuarios)
    jugadores_con_errores_altos = sum(1 for u in usuarios if u["intentos_restantes"] <= 1)
    porcentaje_errores = round((jugadores_con_errores_altos / total_usuarios) * 100, 2) if total_usuarios > 0 else 0

    return render_template(
        "resultados.html",
        clasificacion=clasificacion,
        top_3=top_3,
        porcentaje_errores=porcentaje_errores,
    )

@app.route("/permitir_resultados", methods=["POST"])
def permitir_resultados():
    """
    Permite que el presentador acceda a la página de resultados.
    """
    if not session.get("presentador"):
        return jsonify({"error": "Acceso no autorizado"}), 403  # Solo el presentador puede habilitar

    session["presentador_acceso"] = True
    return jsonify({"mensaje": "Acceso a resultados permitido"}), 200

@app.route("/api/resultados")
def api_resultados():
    """
    Devuelve estadísticas de los jugadores solo si el presentador lo permite.
    """
    if session.get("presentador_acceso") != True:
        return jsonify({"autorizado": False})

    clasificacion = sorted(user_sessions.values(), key=lambda x: x["puntos"], reverse=True)

    for jugador in clasificacion:
        puntaje = jugador["puntos"]
        
        # ✅ Usar valores almacenados en lugar de calcular incorrectamente
        jugador["correctas"] = jugador.get("correctas", 0)
        jugador["incorrectas"] = jugador.get("incorrectas", 0)
        
        # ✅ Generar nombre completo
        jugador["nombre_completo"] = f"{jugador['nombre']} {jugador.get('apellido', '')}".strip()


        # 🔹 DEBUG: Verificar datos antes de enviarlos
    print("✅ Enviando datos de clasificación:")
    for jugador in clasificacion:
        print(f"{jugador['nombre_completo']} - {jugador['puntos']} puntos")

    # Jugador con mayor puntaje
    maxJugador = clasificacion[0] if clasificacion else {"nombre_completo": "-", "puntos": 0, "correctas": 0, "incorrectas": 0}

    # Jugador con menor puntaje
    minJugador = clasificacion[-1] if clasificacion else {"nombre_completo": "-", "puntos": 0, "correctas": 0, "incorrectas": 0}

    # Promedio de puntajes
    promedio_puntajes = round(sum(j["puntos"] for j in clasificacion) / len(clasificacion), 2) if clasificacion else 0

    # 🔥 Distribución de jugadores en rangos de puntaje
    bajo = [{"nombre_completo": j["nombre_completo"], "puntos": j["puntos"]} for j in clasificacion if j["puntos"] <= 200]
    medio = [{"nombre_completo": j["nombre_completo"], "puntos": j["puntos"]} for j in clasificacion if 201 <= j["puntos"] <= 400]
    alto = [{"nombre_completo": j["nombre_completo"], "puntos": j["puntos"]} for j in clasificacion if j["puntos"] > 401]


    # Asegurar que no haya listas vacías para que no afecte el frontend
    if not bajo:
        bajo = [{"nombre_completo": "-", "puntos": "-"}]
    if not medio:
        medio = [{"nombre_completo": "-", "puntos": "-"}]
    if not alto:
        alto = [{"nombre_completo": "-", "puntos": "-"}]

    # Últimos 5 jugadores (de menor a mayor puntaje)
    ultimos_5 = clasificacion[-5:] if len(clasificacion) >= 5 else clasificacion

    # 🔹 DEBUG: Imprimir los datos para verificar
    print("✅ Enviando datos de resultados...")
    print({
        "top3": clasificacion[:3],
        "clasificacion": clasificacion,
        "porcentaje_fallos": round(sum(1 for j in clasificacion if j["puntos"] < 0) / len(clasificacion) * 100, 2) if clasificacion else 0,
        "estadisticas": {
            "promedio": promedio_puntajes,
            "maxJugador": maxJugador,
            "minJugador": minJugador,
            "ultimos_5": ultimos_5
        },
        "distribucion_puntajes": {
            "bajo": bajo,
            "medio": medio,
            "alto": alto
        }
    })

    return jsonify({
        "autorizado": True,
        "top3": clasificacion[:3],
        "clasificacion": clasificacion,
        "porcentaje_fallos": round(sum(1 for j in clasificacion if j["puntos"] < 0) / len(clasificacion) * 100, 2) if clasificacion else 0,
        "estadisticas": {
            "promedio": promedio_puntajes,
            "maxJugador": maxJugador,
            "minJugador": minJugador,
            "ultimos_5": ultimos_5
        },
        "distribucion_puntajes": {
            "bajo": bajo,
            "medio": medio,
            "alto": alto
        }
    })

if __name__ == "__main__":
    init_db()
    socketio.run(app, debug=True)