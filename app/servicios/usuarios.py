"""Registro e inicio de sesión de usuarios."""

from app.extensiones import db
from app.modelos import SALDO_INICIAL, Portafolio, Usuario


class RegistroInvalido(Exception):
    """El registro no se pudo completar; el mensaje se muestra al usuario."""


def registrar_usuario(nombre: str, correo: str, contrasena: str) -> Usuario:
    """Crea el usuario con su saldo inicial y su portafolio vacío.

    Raises:
        RegistroInvalido: si ya existe un usuario con ese correo.
    """
    correo = correo.strip().lower()
    if buscar_por_correo(correo) is not None:
        raise RegistroInvalido("Ya existe una cuenta con ese correo.")

    usuario = Usuario(nombre=nombre.strip(), correo=correo, saldo_educativo=SALDO_INICIAL)
    usuario.establecer_contrasena(contrasena)
    # El portafolio se crea junto con el usuario (relación 1:1 del modelo de datos).
    usuario.portafolio = Portafolio()
    db.session.add(usuario)
    db.session.commit()
    return usuario


def autenticar(correo: str, contrasena: str) -> Usuario | None:
    """Devuelve el usuario si el correo y la contraseña coinciden; si no, None."""
    usuario = buscar_por_correo(correo.strip().lower())
    if usuario is not None and usuario.verificar_contrasena(contrasena):
        return usuario
    return None


def buscar_por_correo(correo: str) -> Usuario | None:
    return db.session.execute(db.select(Usuario).filter_by(correo=correo)).scalar_one_or_none()
