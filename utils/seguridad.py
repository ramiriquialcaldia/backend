import os
import jwt
from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from database import get_connection

ALGORITMO = "HS256"
DURACION_TOKEN_HORAS = 8

seguridad = HTTPBearer(auto_error=False)


# Obtener la clave secreta desde las variables de entorno
def obtener_clave_secreta():
    clave = os.getenv("JWT_SECRET_KEY", "").strip()

    if len(clave) < 32:
        raise HTTPException(
            status_code=503,
            detail="Autenticación no configurada"
        )

    return clave


# Generar token al iniciar sesión
def generar_token(id_usuario: int, primer_ingreso: bool = False):

    ahora = datetime.now(timezone.utc)

    datos = {
        "sub": str(id_usuario),
        "iat": ahora,
        "exp": ahora + timedelta(
            hours=DURACION_TOKEN_HORAS
        ),
        "iss": "centro-vida-ramiriqui",
        "primer_ingreso": primer_ingreso
    }

    return jwt.encode(
        datos,
        obtener_clave_secreta(),
        algorithm=ALGORITMO
    )


# Validar identidad y estado actual del usuario
def obtener_usuario_actual(
    credenciales: HTTPAuthorizationCredentials = Depends(seguridad)
):

    error = HTTPException(
        status_code=401,
        detail="Sesión inválida o expirada",
        headers={"WWW-Authenticate": "Bearer"}
    )

    if not credenciales:
        raise error

    try:
        datos = jwt.decode(
            credenciales.credentials,
            obtener_clave_secreta(),
            algorithms=[ALGORITMO],
            issuer="centro-vida-ramiriqui",
            options={
                "require": [
                    "sub", "iat", "exp", "iss",
                    "primer_ingreso"
                ]
            }
        )

        id_usuario = int(datos["sub"])

    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise error

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT Id, Usuario, PermisosRol, EstadoActivo
            FROM USUARIOS
            WHERE Id = ?
        """, (id_usuario,))

        usuario = cursor.fetchone()

        if not usuario or not usuario[3]:
            raise error

        return {
            "id_usuario": usuario[0],
            "usuario": usuario[1],
            "rol": str(usuario[2]).strip().upper(),
            "primer_ingreso": datos["primer_ingreso"]
        }

    finally:
        cursor.close()
        conn.close()


# Validar acceso de usuarios registrados
def usuario_autorizado(
    usuario: dict = Depends(obtener_usuario_actual)
):

    if usuario["primer_ingreso"]:
        raise HTTPException(
            status_code=403,
            detail="Debe completar su registro"
        )

    if usuario["rol"] not in [
        "ADMIN",
        "ADMINISTRADOR",
        "SUPERVISOR",
        "CONTRATISTA"
    ]:
        raise HTTPException(
            status_code=403,
            detail="Usuario sin permisos"
        )

    return usuario