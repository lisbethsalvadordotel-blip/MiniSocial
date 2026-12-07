
# Parte 4: Interacciones sociales de MiniSocial.
# Este módulo permite dar likes, comentar publicaciones
# y seguir o dejar de seguir a otros usuarios.

import os
from datetime import datetime
import pandas as pd


# Archivos donde se guardan los datos.
USERS_FILE = "users.parquet"
POSTS_FILE = "posts.parquet"
COMMENTS_FILE = "comments.parquet"
INTERACTIONS_FILE = "interactions.parquet"

# Columnas que tendrá cada archivo.
COLS_COMENTARIOS = ["comment_id", "post_id", "user_id", "texto", "fecha"]

# El tipo puede ser "like" o "follow".
COLS_INTERACCIONES = ["interaction_id", "tipo", "user_id", "objetivo_id", "fecha"]

# Cantidad máxima de caracteres permitidos en un comentario.
MAX_COMENTARIO = 200


# ---------- Funciones para leer y escribir ----------

def cargar(archivo, columnas):
    """Lee un archivo Parquet y devuelve sus datos como una lista."""
    if os.path.exists(archivo):
        df = pd.read_parquet(archivo)
        return df.to_dict("records")
    return []


def guardar(archivo, lista, columnas):
    """Guarda una lista de datos en un archivo Parquet."""
    df = pd.DataFrame(lista, columns=columnas)
    df.to_parquet(archivo, index=False)


def siguiente_id(lista, campo):
    """Obtiene el siguiente identificador disponible."""
    mayor = 0
    for elemento in lista:
        if int(elemento[campo]) > mayor:
            mayor = int(elemento[campo])
    return mayor + 1


def ahora():
    """Devuelve la fecha y hora actual."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# ---------- Búsquedas ----------

def buscar_usuario(user_id):
    for u in cargar(USERS_FILE, []):
        if int(u["user_id"]) == user_id:
            return u
    return None


def buscar_post(post_id):
    for p in cargar(POSTS_FILE, []):
        if int(p["post_id"]) == post_id:
            return p
    return None


def nombre_de(user_id):
    u = buscar_usuario(user_id)
    if u is None:
        return "Usuario desconocido"
    return u["nombre"]


# ---------- Likes ----------

def buscar_interaccion(interacciones, tipo, user_id, objetivo_id):
    """Busca una interacción y devuelve su posición."""
    for i in range(len(interacciones)):
        x = interacciones[i]
        if (x["tipo"] == tipo and int(x["user_id"]) == user_id
                and int(x["objetivo_id"]) == objetivo_id):
            return i
    return -1


def dar_like(user_id, post_id):
    if buscar_post(post_id) is None:
        return "Esa publicación no existe."

    interacciones = cargar(INTERACTIONS_FILE, COLS_INTERACCIONES)

    if buscar_interaccion(interacciones, "like", user_id, post_id) != -1:
        return "Ya le diste like a esta publicación."

    interacciones.append({
        "interaction_id": siguiente_id(interacciones, "interaction_id"),
        "tipo": "like",
        "user_id": user_id,
        "objetivo_id": post_id,
        "fecha": ahora(),
    })

    guardar(INTERACTIONS_FILE, interacciones, COLS_INTERACCIONES)
    return "Like agregado."


def quitar_like(user_id, post_id):
    interacciones = cargar(INTERACTIONS_FILE, COLS_INTERACCIONES)

    pos = buscar_interaccion(interacciones, "like", user_id, post_id)

    if pos == -1:
        return "No le habías dado like a esta publicación."

    interacciones.pop(pos)
    guardar(INTERACTIONS_FILE, interacciones, COLS_INTERACCIONES)
    return "Like quitado."


def contar_likes(post_id):
    total = 0

    for x in cargar(INTERACTIONS_FILE, COLS_INTERACCIONES):
        if x["tipo"] == "like" and int(x["objetivo_id"]) == post_id:
            total += 1

    return total


# ---------- Comentarios ----------

def comentar(user_id, post_id, texto):
    texto = texto.strip()
    post = buscar_post(post_id)

    if post is None:
        return "Esa publicación no existe."

    if int(post["user_id"]) == user_id:
        return "Solo puedes comentar publicaciones de otros usuarios."

    if texto == "":
        return "El comentario no puede estar vacío."

    if len(texto) > MAX_COMENTARIO:
        return f"El comentario es muy largo (máximo {MAX_COMENTARIO} caracteres)."

    comentarios = cargar(COMMENTS_FILE, COLS_COMENTARIOS)

    comentarios.append({
        "comment_id": siguiente_id(comentarios, "comment_id"),
        "post_id": post_id,
        "user_id": user_id,
        "texto": texto,
        "fecha": ahora(),
    })

    guardar(COMMENTS_FILE, comentarios, COLS_COMENTARIOS)
    return "Comentario publicado."


def obtener_comentarios(post_id):
    """Devuelve los comentarios de una publicación."""
    resultado = []

    for c in cargar(COMMENTS_FILE, COLS_COMENTARIOS):
        if int(c["post_id"]) == post_id:
            resultado.append(c)

    return resultado


def ver_comentarios(post_id):
    if buscar_post(post_id) is None:
        print("Esa publicación no existe.")
        return

    lista = obtener_comentarios(post_id)

    if len(lista) == 0:
        print("Esta publicación todavía no tiene comentarios.")
        return

    print(f"Comentarios de la publicación {post_id} ({len(lista)}):")

    for c in lista:
        print(f"  [{c['fecha']}] {nombre_de(int(c['user_id']))}: {c['texto']}")


# ---------- Seguir y dejar de seguir ----------

def seguir(user_id, otro_id):
    if user_id == otro_id:
        return "No puedes seguirte a ti mismo."

    if buscar_usuario(otro_id) is None:
        return "Ese usuario no existe."

    interacciones = cargar(INTERACTIONS_FILE, COLS_INTERACCIONES)

    if buscar_interaccion(interacciones, "follow", user_id, otro_id) != -1:
        return "Ya sigues a este usuario."

    interacciones.append({
        "interaction_id": siguiente_id(interacciones, "interaction_id"),
        "tipo": "follow",
        "user_id": user_id,
        "objetivo_id": otro_id,
        "fecha": ahora(),
    })

    guardar(INTERACTIONS_FILE, interacciones, COLS_INTERACCIONES)
    return "Ahora sigues a este usuario."


def dejar_de_seguir(user_id, otro_id):
    interacciones = cargar(INTERACTIONS_FILE, COLS_INTERACCIONES)

    pos = buscar_interaccion(interacciones, "follow", user_id, otro_id)

    if pos == -1:
        return "No sigues a este usuario."

    interacciones.pop(pos)
    guardar(INTERACTIONS_FILE, interacciones, COLS_INTERACCIONES)
    return "Dejaste de seguir a este usuario."


def contar_seguidores(user_id):
    """Cuenta cuántas personas siguen al usuario."""
    total = 0

    for x in cargar(INTERACTIONS_FILE, COLS_INTERACCIONES):
        if x["tipo"] == "follow" and int(x["objetivo_id"]) == user_id:
            total += 1

    return total


def contar_seguidos(user_id):
    """Cuenta cuántas personas sigue el usuario."""
    total = 0

    for x in cargar(INTERACTIONS_FILE, COLS_INTERACCIONES):
        if x["tipo"] == "follow" and int(x["user_id"]) == user_id:
            total += 1

    return total


# ---------- Menú de interacciones ----------

def pedir_numero(mensaje):
    texto = input(mensaje).strip()

    if texto.isdigit():
        return int(texto)

    print("Debes escribir un número.")
    return None


def menu_interacciones(sesion_actual):
    if sesion_actual is None:
        print("Debes iniciar sesión primero.")
        return

    while True:
        print("\n--- Interacciones ---")
        print("1. Dar like  2. Quitar like  3. Comentar  4. Ver comentarios")
        print("5. Seguir usuario  6. Dejar de seguir  7. Volver")

        op = input("Opción: ").strip()

        if op == "1":
            pid = pedir_numero("ID de la publicación: ")
            if pid is not None:
                print(dar_like(sesion_actual, pid))

        elif op == "2":
            pid = pedir_numero("ID de la publicación: ")
            if pid is not None:
                print(quitar_like(sesion_actual, pid))

        elif op == "3":
            pid = pedir_numero("ID de la publicación: ")
            if pid is not None:
                texto = input("Comentario: ")
                print(comentar(sesion_actual, pid, texto))

        elif op == "4":
            pid = pedir_numero("ID de la publicación: ")
            if pid is not None:
                ver_comentarios(pid)

        elif op == "5":
            uid = pedir_numero("ID del usuario a seguir: ")
            if uid is not None:
                print(seguir(sesion_actual, uid))

        elif op == "6":
            uid = pedir_numero("ID del usuario a dejar de seguir: ")
            if uid is not None:
                print(dejar_de_seguir(sesion_actual, uid))

        elif op == "7":
            break

        else:
            print("Opción inválida.")
