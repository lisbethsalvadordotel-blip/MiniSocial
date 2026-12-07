
import os
import re
import secrets
import hashlib
import hmac
from datetime import datetime
import pandas as pd

# Archivo donde se guardan los usuarios.
USERS_FILE = "users.parquet"

# Columnas que tendrá el registro de usuarios.
COLUMNAS = [
    "user_id",
    "nombre",
    "correo",
    "password_hash",
    "salt",
    "descripcion",
    "fecha_registro"
]

ITERACIONES = 100_000

# Variable que guarda el usuario que inició sesión.
sesion_actual = None


# Carga los usuarios registrados.
def cargar_usuarios():
    if os.path.exists(USERS_FILE):
        return pd.read_parquet(USERS_FILE)
    return pd.DataFrame(columns=COLUMNAS)


# Guarda los usuarios en el archivo.
def guardar_usuarios(df):
    df.to_parquet(USERS_FILE, index=False)


# Comprueba que el correo tenga un formato válido.
def validar_correo(correo):
    patron = r"^[\w\.-]+@[\w\.-]+\.\w{2,}$"
    return re.match(patron, correo) is not None


# Comprueba si el correo ya está registrado.
def correo_existe(correo, df):
    return correo.lower() in df["correo"].str.lower().values


# Genera un valor aleatorio para proteger la contraseña.
def generar_salt():
    return secrets.token_hex(16)


# Convierte la contraseña en un hash seguro.
def hashear_password(password, salt):
    h = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        ITERACIONES
    )
    return h.hex()


# Genera el siguiente ID disponible.
def siguiente_id(df):
    return 1 if df.empty else int(df["user_id"].max()) + 1


# Registra un usuario nuevo.
def registrar_usuario():
    df = cargar_usuarios()

    nombre = input("Nombre: ").strip()
    if not nombre:
        print("El nombre no puede estar vacío.")
        return

    correo = input("Correo: ").strip().lower()
    if not validar_correo(correo):
        print("Correo con formato inválido.")
        return

    if correo_existe(correo, df):
        print("Ese correo ya está registrado.")
        return

    password = input("Contraseña (mín. 6 caracteres): ")
    if len(password) < 6:
        print("La contraseña es muy corta.")
        return

    salt = generar_salt()

    nuevo = {
        "user_id": siguiente_id(df),
        "nombre": nombre,
        "correo": correo,
        "password_hash": hashear_password(password, salt),
        "salt": salt,
        "descripcion": "",
        "fecha_registro": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    df = pd.concat([df, pd.DataFrame([nuevo])], ignore_index=True)
    guardar_usuarios(df)

    print("Usuario registrado con éxito.")


# Permite iniciar sesión.
def iniciar_sesion():
    global sesion_actual

    if sesion_actual is not None:
        print("Ya hay una sesión activa. Cierra sesión primero.")
        return

    df = cargar_usuarios()

    correo = input("Correo: ").strip().lower()
    password = input("Contraseña: ")

    fila = df[df["correo"].str.lower() == correo]

    if fila.empty:
        print("Credenciales incorrectas.")
        return

    usuario = fila.iloc[0]
    hash_ingresado = hashear_password(password, usuario["salt"])

    if hmac.compare_digest(hash_ingresado, usuario["password_hash"]):
        sesion_actual = int(usuario["user_id"])
        print(f"Bienvenido, {usuario['nombre']}.")
    else:
        print("Credenciales incorrectas.")


# Cierra la sesión actual.
def cerrar_sesion():
    global sesion_actual

    if sesion_actual is None:
        print("No hay sesión activa.")
    else:
        sesion_actual = None
        print("Sesión cerrada.")


# Muestra el menú principal del sistema.
def menu():
    while True:
        print("\n--- MENÚ PRINCIPAL ---")
        print("1. Registrarse")
        print("2. Iniciar sesión")
        print("3. Cerrar sesión")
        print("4. Ver usuarios registrados")
        print("5. Gestionar mi perfil")
        print("6. Salir")

        op = input("Opción: ").strip()

        if op == "1":
            registrar_usuario()

        elif op == "2":
            iniciar_sesion()

        elif op == "3":
            cerrar_sesion()

        elif op == "4":
            print(cargar_usuarios()[["user_id", "nombre", "correo"]])

        elif op == "5":
            if sesion_actual is None:
                print("Debes iniciar sesión primero.")
            else:
                from perfiles import menu_perfil
                menu_perfil(sesion_actual)

        elif op == "6":
            print("Hasta pronto.")
            break

        else:
            print("Opción inválida.")


# Ejecuta el menú cuando se abre este archivo directamente.
if __name__ == "__main__":
    menu()
