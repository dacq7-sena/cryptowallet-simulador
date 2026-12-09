"""Fábrica de la aplicación Flask de CryptoWallet Educativa (módulo simulador).

Uso:
    flask --app app run --debug
"""

from flask import Flask, render_template

from app.config import Config
from app.extensiones import csrf, db
from app.formato import formatear_cantidad, formatear_usd


def create_app(configuracion: type = Config) -> Flask:
    """Crea y configura la aplicación (patrón Application Factory)."""
    app = Flask(__name__)
    app.config.from_object(configuracion)

    db.init_app(app)
    csrf.init_app(app)

    # Los blueprints se importan aquí para evitar importaciones circulares.
    from app.rutas import auth, mercado, portafolio

    app.register_blueprint(auth.bp)
    app.register_blueprint(mercado.bp)
    app.register_blueprint(portafolio.bp)

    _registrar_filtros(app)
    _registrar_errores(app)

    from app.comandos import registrar_comandos

    registrar_comandos(app)
    return app


def _registrar_filtros(app: Flask) -> None:
    """Filtros de Jinja para mostrar números con el formato colombiano."""
    app.add_template_filter(formatear_usd, "usd")
    app.add_template_filter(formatear_cantidad, "cantidad")


def _registrar_errores(app: Flask) -> None:
    @app.errorhandler(404)
    def no_encontrado(_error):
        return render_template("error.html", titulo="Página no encontrada"), 404

    @app.errorhandler(500)
    def error_interno(_error):
        db.session.rollback()
        return render_template("error.html", titulo="Ocurrió un error"), 500
