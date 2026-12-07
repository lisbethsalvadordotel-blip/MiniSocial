
# Módulo de gestión de perfiles de MiniSocial.
# En este módulo se trabaja con la información personal de cada usuario.

import os
import pandas as pd

# Importamos las funciones de publicaciones.
from publicaciones import obtener_publicaciones_propias

# Importamos las funciones para contar seguidores.
from interacciones import contar_seguidores, contar_seguidos


# Indicamos la ubicación del archivo donde se guardan los usuarios.
# Se utiliza la misma carpeta donde está este archivo Python.
USERS_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "users.parquet"
)


# Creamos la clase Perfil para organizar las funciones
# que permiten consultar y modificar los perfiles.
class Perfil:

    # Constructor de la clase.
    # Recibe el ID del usuario para identificar su perfil.
    def __init__(self, user_id):
        self.user_id = user_id

        # Cargamos los usuarios cuando creamos el objeto.
        self.usuarios = self.cargar_usuarios()

    # Método para cargar los usuarios desde el archivo Parquet.
    def cargar_usuarios(self):

        # Comprobamos si el archivo existe.
        if os.path.exists(USERS_FILE):

            # Leemos el archivo y devolvemos los datos.
            return pd.read_parquet(USERS_FILE)

        # Si el archivo no existe, devolvemos una tabla vacía.
        return pd.DataFrame()

    # Método para mostrar la información del perfil.
    def mostrar_perfil(self):

        # Buscamos en la tabla al usuario que tiene el ID indicado.
        perfil = self.usuarios[
            self.usuarios["user_id"] == self.user_id
        ]

        # Comprobamos si encontramos el usuario.
        if perfil.empty:
            print("No se encontró el perfil.")
            return

        # Obtenemos la primera fila con los datos del usuario.
        usuario = perfil.iloc[0]

        # Mostramos la información personal en pantalla.
        print("\n--- MI PERFIL ---")
        print("Nombre:", usuario["nombre"])
        print("Correo:", usuario["correo"])
        print("Descripción:", usuario["descripcion"])
        print("Fecha de registro:", usuario["fecha_registro"])

    # Método para permitir que el usuario cambie su nombre.
    def editar_nombre(self):

        # Buscamos al usuario que inició la operación.
        perfil = self.usuarios[
            self.usuarios["user_id"] == self.user_id
        ]

        # Verificamos que el usuario exista.
        if perfil.empty:
            print("No se encontró el usuario.")
            return

        # Solicitamos el nuevo nombre y eliminamos espacios sobrantes.
        nuevo_nombre = input("Escribe tu nuevo nombre: ").strip()

        # Evitamos que el usuario guarde un nombre vacío.
        if not nuevo_nombre:
            print("El nombre no puede estar vacío.")
            return

        # Actualizamos el nombre en la tabla del usuario correspondiente.
        self.usuarios.loc[
            self.usuarios["user_id"] == self.user_id,
            "nombre"
        ] = nuevo_nombre

        # Guardamos los cambios en el archivo Parquet.
        self.usuarios.to_parquet(USERS_FILE, index=False)

        # Informamos que la modificación se realizó correctamente.
        print("Nombre actualizado correctamente.")


    # Método para permitir que el usuario cambie su descripción personal.
    def editar_descripcion(self):

        # Buscamos al usuario mediante su identificador.
        perfil = self.usuarios[
            self.usuarios["user_id"] == self.user_id
        ]

        # Comprobamos que el usuario exista.
        if perfil.empty:
            print("No se encontró el usuario.")
            return

        # Solicitamos la nueva descripción.
        nueva_descripcion = input(
            "Escribe tu nueva descripción: "
        ).strip()

        # Actualizamos la descripción del usuario en la tabla.
        self.usuarios.loc[
            self.usuarios["user_id"] == self.user_id,
            "descripcion"
        ] = nueva_descripcion

        # Guardamos los cambios en el archivo Parquet.
        self.usuarios.to_parquet(USERS_FILE, index=False)

        # Confirmamos que la descripción fue actualizada.
        print("Descripción actualizada correctamente.")


    # Método para mostrar las publicaciones del usuario.
    def mostrar_publicaciones(self):

        # Obtenemos las publicaciones que pertenecen al usuario.
        publicaciones = obtener_publicaciones_propias(self.user_id)

        # Comprobamos si tiene publicaciones.
        if not publicaciones:
            print("No tienes publicaciones.")
            return

        # Mostramos cada publicación.
        print("\n--- MIS PUBLICACIONES ---")

        for publicacion in publicaciones:
            print("ID:", publicacion["post_id"])
            print("Fecha:", publicacion["fecha"])
            print("Contenido:", publicacion["contenido"])
            print("-" * 35)

    # Método para contar las publicaciones del usuario.
    def contar_mis_publicaciones(self):

        # Obtenemos las publicaciones del usuario.
        publicaciones = obtener_publicaciones_propias(self.user_id)

        # Devolvemos la cantidad de publicaciones.
        return len(publicaciones)

    # Método para mostrar las estadísticas del perfil.
    def mostrar_estadisticas(self):

        # Consultamos las cantidades de publicaciones y seguidores.
        publicaciones = self.contar_mis_publicaciones()
        seguidores = contar_seguidores(self.user_id)
        seguidos = contar_seguidos(self.user_id)

        # Mostramos las estadísticas.
        print("\n--- ESTADÍSTICAS DE MI PERFIL ---")
        print("Publicaciones:", publicaciones)
        print("Seguidores:", seguidores)
        print("Personas que sigo:", seguidos)



# Menú para gestionar el perfil del usuario.
def menu_perfil(user_id):

    mi_perfil = Perfil(user_id)

    while True:
        print("\n--- GESTIÓN DE MI PERFIL ---")
        print("1. Mostrar mi perfil")
        print("2. Editar nombre")
        print("3. Editar descripción")
        print("4. Ver mis publicaciones")
        print("5. Ver estadísticas")
        print("6. Volver")

        opcion = input("Selecciona una opción: ").strip()

        if opcion == "1":
            mi_perfil.mostrar_perfil()

        elif opcion == "2":
            mi_perfil.editar_nombre()

        elif opcion == "3":
            mi_perfil.editar_descripcion()

        elif opcion == "4":
            mi_perfil.mostrar_publicaciones()

        elif opcion == "5":
            mi_perfil.mostrar_estadisticas()

        elif opcion == "6":
            print("Volviendo al menú principal...")
            break

        else:
            print("Opción inválida.")
