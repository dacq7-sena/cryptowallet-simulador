"""Rutas del mercado: catálogo de criptomonedas y formulario para comprar o vender."""

from decimal import Decimal

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from app.extensiones import db
from app.formato import formatear_cantidad, formatear_usd
from app.formularios import FormularioBusqueda, FormularioOperacion
from app.modelos import Criptomoneda, Posicion
from app.rutas.auth import login_requerido
from app.servicios.simulador import OperacionInvalida, comprar, vender

bp = Blueprint("mercado", __name__, url_prefix="/mercado")


@bp.get("/")
@login_requerido
def listar():
    # La búsqueda viaja por GET (/mercado/?q=bit) y filtra por nombre o símbolo.
    busqueda = FormularioBusqueda(request.args)
    consulta = db.select(Criptomoneda).order_by(Criptomoneda.id_cripto)
    texto = (busqueda.q.data or "").strip()
    if texto and busqueda.validate():
        patron = f"%{texto}%"
        consulta = consulta.where(
            Criptomoneda.nombre.ilike(patron) | Criptomoneda.simbolo.ilike(patron)
        )
    criptomonedas = db.session.execute(consulta).scalars().all()
    return render_template(
        "mercado/listar.html", criptomonedas=criptomonedas, busqueda=busqueda, texto=texto
    )


@bp.route("/<simbolo>", methods=["GET", "POST"])
@login_requerido
def operar(simbolo: str):
    criptomoneda = db.session.execute(
        db.select(Criptomoneda).filter_by(simbolo=simbolo.upper())
    ).scalar_one_or_none()
    if criptomoneda is None:
        abort(404)

    formulario = FormularioOperacion()
    if formulario.validate_on_submit():
        cantidad = Decimal(formulario.cantidad.data)
        try:
            if formulario.tipo.data == "COMPRA":
                operacion = comprar(g.usuario.id_usuario, criptomoneda.id_cripto, cantidad)
                verbo = "Compró"
            elif formulario.tipo.data == "VENTA":
                operacion = vender(g.usuario.id_usuario, criptomoneda.id_cripto, cantidad)
                verbo = "Vendió"
            else:
                abort(400)
        except OperacionInvalida as error:
            flash(str(error), "error")
        else:
            flash(
                f"{verbo} {formatear_cantidad(operacion.cantidad)} {criptomoneda.simbolo} "
                f"por USD {formatear_usd(operacion.total_usd)}.",
                "exito",
            )
            # Patrón Post/Redirect/Get: al recargar no se repite la operación.
            return redirect(url_for("mercado.operar", simbolo=criptomoneda.simbolo))

    posicion = db.session.execute(
        db.select(Posicion).filter_by(
            id_portafolio=g.usuario.portafolio.id_portafolio, id_cripto=criptomoneda.id_cripto
        )
    ).scalar_one_or_none()
    return render_template(
        "mercado/operar.html",
        criptomoneda=criptomoneda,
        formulario=formulario,
        cantidad_disponible=posicion.cantidad if posicion else Decimal("0"),
    )
