"""Rutas del portafolio: resumen de inversiones e historial de operaciones."""

from datetime import datetime, time, timedelta

from flask import Blueprint, g, redirect, render_template, request, url_for

from app.extensiones import db
from app.formularios import FormularioFiltroHistorial
from app.modelos import Operacion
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
    """Historial con filtro opcional por tipo y rango de fechas (parámetros GET)."""
    filtro = FormularioFiltroHistorial(request.args)
    consulta = (
        db.select(Operacion)
        .filter_by(id_usuario=g.usuario.id_usuario)
        .order_by(Operacion.fecha.desc(), Operacion.id_operacion.desc())
    )
    hay_filtro = any(request.args.get(campo) for campo in ("tipo", "desde", "hasta"))
    if hay_filtro and filtro.validate():
        if filtro.tipo.data:
            consulta = consulta.where(Operacion.tipo == filtro.tipo.data)
        if filtro.desde.data:
            consulta = consulta.where(
                Operacion.fecha >= datetime.combine(filtro.desde.data, time.min)
            )
        if filtro.hasta.data:
            # Se incluye todo el día final: fecha < día siguiente a las 00:00.
            dia_siguiente = datetime.combine(filtro.hasta.data + timedelta(days=1), time.min)
            consulta = consulta.where(Operacion.fecha < dia_siguiente)
    operaciones = db.session.execute(consulta).scalars().all()
    return render_template(
        "portafolio/historial.html",
        operaciones=operaciones,
        filtro=filtro,
        hay_filtro=hay_filtro,
    )
