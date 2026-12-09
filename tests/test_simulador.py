"""Pruebas de las reglas de negocio del simulador (servicios/simulador.py)."""

from decimal import Decimal

import pytest

from app.extensiones import db
from app.modelos import Operacion, Posicion
from app.servicios.simulador import OperacionInvalida, comprar, resumir_portafolio, vender


def test_compra_descuenta_saldo_y_crea_posicion(usuario, btc):
    operacion = comprar(usuario.id_usuario, btc.id_cripto, Decimal("0.01"))

    assert operacion.tipo == "COMPRA"
    assert usuario.saldo_educativo == Decimal("9027.50")  # 10.000 - 0,01 x 97.250
    posicion = db.session.execute(db.select(Posicion)).scalar_one()
    assert posicion.cantidad == Decimal("0.01")
    assert usuario.portafolio.valor_total == Decimal("972.50")


def test_compra_con_saldo_insuficiente_no_cambia_nada(usuario, btc):
    with pytest.raises(OperacionInvalida, match="Saldo insuficiente"):
        comprar(usuario.id_usuario, btc.id_cripto, Decimal("1"))  # cuesta USD 97.250

    assert usuario.saldo_educativo == Decimal("10000.00")
    assert db.session.execute(db.select(Operacion)).first() is None


@pytest.mark.parametrize("cantidad", [Decimal("0"), Decimal("-1"), Decimal("0.000000001")])
def test_cantidades_invalidas_se_rechazan(usuario, btc, cantidad):
    with pytest.raises(OperacionInvalida):
        comprar(usuario.id_usuario, btc.id_cripto, cantidad)


def test_venta_parcial_devuelve_saldo(usuario, btc):
    comprar(usuario.id_usuario, btc.id_cripto, Decimal("0.02"))
    vender(usuario.id_usuario, btc.id_cripto, Decimal("0.005"))

    assert usuario.saldo_educativo == Decimal("8541.25")  # 10.000 - 1.945 + 486,25
    posicion = db.session.execute(db.select(Posicion)).scalar_one()
    assert posicion.cantidad == Decimal("0.015")


def test_vender_todo_elimina_la_posicion(usuario, btc):
    comprar(usuario.id_usuario, btc.id_cripto, Decimal("0.01"))
    vender(usuario.id_usuario, btc.id_cripto, Decimal("0.01"))

    assert usuario.saldo_educativo == Decimal("10000.00")
    assert db.session.execute(db.select(Posicion)).first() is None
    assert usuario.portafolio.valor_total == Decimal("0.00")
    assert len(usuario.operaciones) == 2


def test_no_se_puede_vender_mas_de_lo_que_se_tiene(usuario, btc):
    comprar(usuario.id_usuario, btc.id_cripto, Decimal("0.01"))

    with pytest.raises(OperacionInvalida, match="tiene 0,01"):
        vender(usuario.id_usuario, btc.id_cripto, Decimal("0.02"))


def test_resumen_calcula_ganancia_cuando_sube_el_precio(usuario, btc):
    comprar(usuario.id_usuario, btc.id_cripto, Decimal("0.01"))
    btc.precio_actual = Decimal("107250")  # el precio sube USD 10.000
    db.session.commit()

    resumen = resumir_portafolio(usuario)

    assert resumen.valor_criptomonedas == Decimal("1072.50")
    assert resumen.patrimonio_total == Decimal("10100.00")
    assert resumen.ganancia == Decimal("100.00")
    assert resumen.rentabilidad_porcentaje == Decimal("1.00")
