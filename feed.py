"""Feed y búsqueda de MiniSocial."""

from interacciones import USERS_FILE, cargar, contar_likes, nombre_de, ver_comentarios
from publicaciones import cargar_publicaciones


def mostrar_feed(user_id=None, palabras_clave=""):
    palabras = palabras_clave.casefold().split()
    publicaciones = sorted(
        reversed(cargar_publicaciones()), key=lambda post: post["fecha"], reverse=True
    )
    hay_resultados = False
    for post in publicaciones:
        autor_id = int(post["user_id"])
        if user_id is not None and autor_id != user_id:
            continue
        contenido = post["contenido"].casefold()
        if not all(palabra in contenido for palabra in palabras):
            continue
        hay_resultados = True
        post_id = int(post["post_id"])
        print(f"\nPublicación #{post_id} | {post['fecha']}")
        print(f"Por {nombre_de(autor_id)} (usuario #{autor_id})")
        print(post["contenido"])
        print(f"Likes: {contar_likes(post_id)}")
        ver_comentarios(post_id)
    if not hay_resultados:
        print("No se encontraron publicaciones.")


def menu_feed():
    while True:
        opcion = input("\nFeed de MiniSocial\n1. Ver todas  2. Filtrar o buscar  3. Volver\nOpción: ").strip()
        if opcion == "1":
            mostrar_feed()
        elif opcion == "2":
            for usuario in cargar(USERS_FILE, []):
                print(f"  {usuario['user_id']}. {usuario['nombre']}")
            filtro = input("ID del usuario (Enter para todos): ").strip()
            if filtro and not filtro.isdecimal():
                print("Escribe un ID numérico.")
                continue
            mostrar_feed(int(filtro) if filtro else None, input("Palabras clave (Enter para omitir): "))
        elif opcion == "3":
            return
        else:
            print("Opción inválida.")


if __name__ == "__main__":
    menu_feed()
