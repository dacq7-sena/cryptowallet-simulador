"""Rutas de registro, inicio y cierre de sesión."""

from functools import wraps

from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for

from app.extensiones import db
from app.formularios import FormularioIngreso, FormularioRegistro, FormularioVacio
from app.modelos import Usuario
from app.servicios.usuarios import RegistroInvalido, autenticar, registrar_usuario

bp = Blueprint("auth", __name__)


@bp.before_app_request
def cargar_usuario_en_sesion():
    """Antes de cada petición, deja en g.usuario al usuario que inició sesión (o None)."""
    id_usuario = session.get("id_usuario")
    g.usuario = db.session.get(Usuario, id_usuario) if id_usuario else None


@bp.app_context_processor
def inyectar_formulario_salir():
    """Hace disponible en todas las plantillas el formulario (con CSRF) del botón Salir."""
    return {"formulario_salir": FormularioVacio()}


def login_requerido(vista):
    """Decorador: si no hay sesión iniciada, envía al usuario a la página de ingreso."""

    @wraps(vista)
    def vista_protegida(*args, **kwargs):
        if g.usuario is None:
            flash("Inicie sesión para continuar.", "info")
            return redirect(url_for("auth.ingresar", siguiente=request.path))
        return vista(*args, **kwargs)

    return vista_protegida


@bp.route("/ingresar", methods=["GET", "POST"])
def ingresar():
    formulario = FormularioIngreso()
    if formulario.validate_on_submit():
        usuario = autenticar(formulario.correo.data, formulario.contrasena.data)
        if usuario is None:
            flash("Correo o contraseña incorrectos.", "error")
        else:
            # Se limpia la sesión anterior para evitar la fijación de sesión.
            session.clear()
            session["id_usuario"] = usuario.id_usuario
            flash(f"Bienvenido, {usuario.nombre}.", "exito")
            return redirect(_destino_seguro(request.args.get("siguiente")))
    return render_template("auth/ingresar.html", formulario=formulario)


@bp.route("/registro", methods=["GET", "POST"])
def registro():
    formulario = FormularioRegistro()
    if formulario.validate_on_submit():
        try:
            usuario = registrar_usuario(
                formulario.nombre.data, formulario.correo.data, formulario.contrasena.data
            )
        except RegistroInvalido as error:
            flash(str(error), "error")
        else:
            session.clear()
            session["id_usuario"] = usuario.id_usuario
            flash("Cuenta creada. Tiene USD 10.000 de saldo educativo para practicar.", "exito")
            return redirect(url_for("mercado.listar"))
    return render_template("auth/registro.html", formulario=formulario)


@bp.post("/salir")
def salir():
    # Cerrar sesión cambia el estado, por eso es POST y lleva token CSRF.
    if FormularioVacio().validate_on_submit():
        session.clear()
        flash("Sesión cerrada.", "info")
    return redirect(url_for("auth.ingresar"))


def _destino_seguro(siguiente: str | None) -> str:
    """Solo permite redirigir a rutas internas, para evitar redirecciones abiertas."""
    if siguiente and siguiente.startswith("/") and not siguiente.startswith("//"):
        return siguiente
    return url_for("portafolio.resumen")
