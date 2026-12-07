
# Sistema de publicaciones
import os
import secrets
from datetime import datetime
import pandas as pd

USERS_FILE = 'users.parquet'
POSTS_FILE = 'posts.parquet'
COMMENTS_FILE = 'comments.parquet'
INTERACTIONS_FILE = 'interactions.parquet'

COLS_POSTS = ['post_id', 'user_id', 'contenido', 'fecha']
COLS_COMENTARIOS = ['comment_id', 'post_id', 'user_id', 'texto', 'fecha']
COLS_INTERACCIONES = ['interaction_id', 'tipo', 'user_id', 'objetivo_id', 'fecha']


class Publicacion:
    """Representa UNA publicación: sus datos (atributos) y lo que se puede hacer con ella (métodos)."""

    def __init__(self, post_id, user_id, contenido, fecha=None):
        self.post_id = post_id
        self.user_id = user_id
        self.contenido = contenido
        self.fecha = fecha or datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    @classmethod
    def desde_diccionario(cls, d):
        """Reconstruye una Publicacion a partir de una fila leída del parquet."""
        return cls(int(d['post_id']), int(d['user_id']), d['contenido'], d['fecha'])

    def a_diccionario(self):
        return vars(self).copy()

    def es_de(self, user_id):
        """True si la publicación pertenece a ese usuario."""
        return self.user_id == user_id

    def editar(self, nuevo_contenido):
        self.contenido = nuevo_contenido

    def mostrar(self):
        print(f"ID: {self.post_id} | Fecha: {self.fecha}")
        print(self.contenido)
        print('-' * 35)


def cargar_publicaciones():
    if os.path.exists(POSTS_FILE):
        return pd.read_parquet(POSTS_FILE).to_dict('records')
    return []


def guardar_publicaciones(publicaciones):
    pd.DataFrame(publicaciones, columns=COLS_POSTS).to_parquet(POSTS_FILE, index=False)


def usuario_existe_publicaciones(user_id):
    if user_id is None or not os.path.exists(USERS_FILE):
        return False
    return user_id in pd.read_parquet(USERS_FILE)['user_id'].values


def generar_id_publicacion(publicaciones):
    # ID numérico aleatorio para evitar reutilizar IDs eliminados.
    ids = [p['post_id'] for p in publicaciones]
    while True:
        nuevo = secrets.randbelow(10**12) + 1
        if nuevo not in ids:
            return nuevo


def crear_publicacion(user_id, contenido):
    if not usuario_existe_publicaciones(user_id):
        return 'Debes iniciar sesión primero.'
    contenido = contenido.strip()
    if not contenido:
        return 'La publicación no puede estar vacía.'
    publicaciones = cargar_publicaciones()
    post = Publicacion(generar_id_publicacion(publicaciones), user_id, contenido)
    publicaciones.append(post.a_diccionario())
    guardar_publicaciones(publicaciones)
    return 'Publicación creada con éxito.'


def obtener_publicaciones_propias(user_id):
    return [p for p in cargar_publicaciones() if p['user_id'] == user_id]


def ver_publicaciones_propias(user_id):
    publicaciones = obtener_publicaciones_propias(user_id)
    if not publicaciones:
        print('No tienes publicaciones.')
    for p in publicaciones:
        Publicacion.desde_diccionario(p).mostrar()


def editar_publicacion(user_id, post_id, contenido):
    if not usuario_existe_publicaciones(user_id):
        return 'Debes iniciar sesión primero.'
    contenido = contenido.strip()
    if not contenido:
        return 'La publicación no puede estar vacía.'
    publicaciones = cargar_publicaciones()
    for i in range(len(publicaciones)):
        pub = Publicacion.desde_diccionario(publicaciones[i])
        if pub.post_id == post_id and pub.es_de(user_id):
            pub.editar(contenido)
            publicaciones[i] = pub.a_diccionario()
            guardar_publicaciones(publicaciones)
            return 'Publicación editada con éxito.'
    return 'Publicación no encontrada o no te pertenece.'


def limpiar_datos_de_post(post_id):
    """Borra los comentarios y likes de una publicación eliminada,
    para que no queden datos huérfanos en los archivos de la parte 4."""
    if os.path.exists(COMMENTS_FILE):
        restantes = []
        for c in pd.read_parquet(COMMENTS_FILE).to_dict('records'):
            if int(c['post_id']) != post_id:
                restantes.append(c)
        pd.DataFrame(restantes, columns=COLS_COMENTARIOS).to_parquet(COMMENTS_FILE, index=False)

    if os.path.exists(INTERACTIONS_FILE):
        restantes = []
        for x in pd.read_parquet(INTERACTIONS_FILE).to_dict('records'):
            es_like_del_post = x['tipo'] == 'like' and int(x['objetivo_id']) == post_id
            if not es_like_del_post:
                restantes.append(x)
        pd.DataFrame(restantes, columns=COLS_INTERACCIONES).to_parquet(INTERACTIONS_FILE, index=False)


def eliminar_publicacion(user_id, post_id):
    if not usuario_existe_publicaciones(user_id):
        return 'Debes iniciar sesión primero.'
    publicaciones = cargar_publicaciones()
    for i in range(len(publicaciones)):
        pub = Publicacion.desde_diccionario(publicaciones[i])
        if pub.post_id == post_id and pub.es_de(user_id):
            publicaciones.pop(i)
            guardar_publicaciones(publicaciones)
            limpiar_datos_de_post(post_id)
            return 'Publicación eliminada con éxito.'
    return 'Publicación no encontrada o no te pertenece.'


def menu_publicaciones(sesion_actual):
    if not usuario_existe_publicaciones(sesion_actual):
        print('Debes iniciar sesión primero.')
        return
    while True:
        print('\n--- Mis publicaciones ---')
        print('1. Crear publicación  2. Ver mis publicaciones')
        print('3. Editar publicación  4. Eliminar publicación  5. Volver')
        op = input('Opción: ').strip()
        if op == '1':
            print(crear_publicacion(sesion_actual, input('Contenido: ')))
        elif op == '2':
            ver_publicaciones_propias(sesion_actual)
        elif op in ('3', '4'):
            ver_publicaciones_propias(sesion_actual)
            pid = input('ID de la publicación: ').strip()
            if not pid.isdigit():
                print('Debes escribir un número.')
                continue
            if op == '3':
                print(editar_publicacion(sesion_actual, int(pid), input('Nuevo contenido: ')))
            else:
                if input('¿Eliminar? Se borrarán también sus comentarios y likes (s/n): ').strip().lower() == 's':
                    print(eliminar_publicacion(sesion_actual, int(pid)))
                else:
                    print('Eliminación cancelada.')
        elif op == '5':
            break
        else:
            print('Opción inválida.')

