"""Rutas del portafolio: resumen de inversiones e historial de operaciones."""

from flask import Blueprint, g, redirect, render_template, url_for

from app.rutas.auth import login_requerido
from app.servicios.simulador import resumir_portafolio

bp = Blueprint("portafolio", __name__)


@bp.get("/")
def inicio():
    """La raíz lleva al portafolio si hay sesión, o a la página de ingreso si no."""
    destino = "portafolio.resumen" if g.usuario else "auth.ingresar"
    return redirect(url_for(destino))


@bp.get("/portafolio")
@login_requerido
def resumen():
    return render_template("portafolio/resumen.html", resumen=resumir_portafolio(g.usuario))


@bp.get("/historial")
@login_requerido
def historial():
    # Las operaciones ya vienen ordenadas de la más reciente a la más antigua (ver modelo).
    return render_template("portafolio/historial.html", operaciones=g.usuario.operaciones)
