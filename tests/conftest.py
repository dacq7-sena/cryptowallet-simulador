"""Configuración común de las pruebas: aplicación con SQLite en memoria y datos base."""

from decimal import Decimal

import pytest

from app import create_app
from app.config import ConfigPruebas
from app.extensiones import db
from app.modelos import Criptomoneda
from app.servicios.usuarios import registrar_usuario

CONTRASENA = "Clave2026"


@pytest.fixture
def app():
    aplicacion = create_app(ConfigPruebas)
    with aplicacion.app_context():
        db.create_all()
        db.session.add_all(
            [
                Criptomoneda(nombre="Bitcoin", simbolo="BTC", precio_actual=Decimal("97250")),
                Criptomoneda(nombre="Ethereum", simbolo="ETH", precio_actual=Decimal("3610.5")),
            ]
        )
        db.session.commit()
        yield aplicacion
        db.session.remove()
        db.drop_all()


@pytest.fixture
def usuario(app):
    """Usuario nuevo con USD 10.000 de saldo y portafolio vacío."""
    return registrar_usuario("Laura Gómez", "laura@correo.com", CONTRASENA)


@pytest.fixture
def btc(app):
    return db.session.execute(db.select(Criptomoneda).filter_by(simbolo="BTC")).scalar_one()


@pytest.fixture
def cliente(app):
    return app.test_client()


@pytest.fixture
def cliente_con_sesion(cliente, usuario):
    cliente.post("/ingresar", data={"correo": "laura@correo.com", "contrasena": CONTRASENA})
    return cliente
