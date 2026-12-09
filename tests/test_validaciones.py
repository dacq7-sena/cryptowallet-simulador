"""Pruebas de validación de datos: textos, números, caracteres especiales, longitudes y fechas."""

from datetime import date, datetime, timedelta
from decimal import Decimal

import pytest

from app.extensiones import db
from app.modelos import Operacion
from app.servicios.simulador import comprar


def registrar(cliente, **cambios):
    datos = {
        "nombre": "María José Ñáñez",
        "correo": "maria@correo.com",
        "contrasena": "Clave2026",
        "confirmacion": "Clave2026",
    }
    datos.update(cambios)
    return cliente.post("/registro", data=datos, follow_redirects=True).get_data(as_text=True)


# --- Textos, caracteres especiales y longitudes en el registro ------------------------------


def test_nombre_con_tildes_y_enie_es_valido(cliente):
    assert "Cuenta creada" in registrar(cliente)


@pytest.mark.parametrize(
    "nombre, mensaje",
    [
        ("", "Escriba su nombre."),
        ("Al", "entre 3 y 80 caracteres"),
        ("A" * 81, "entre 3 y 80 caracteres"),
        ("Diego123", "solo puede tener letras y espacios"),
        ("<script>alert(1)</script>", "solo puede tener letras y espacios"),
        ("Diego; DROP TABLE usuario", "solo puede tener letras y espacios"),
    ],
)
def test_nombres_invalidos(cliente, nombre, mensaje):
    assert mensaje in registrar(cliente, nombre=nombre)


@pytest.mark.parametrize(
    "correo, mensaje",
    [
        ("sin-arroba.com", "formato válido"),
        ("usuario@", "formato válido"),
        ("a" * 110 + "@correo.com", "más de 120 caracteres"),
    ],
)
def test_correos_invalidos(cliente, correo, mensaje):
    assert mensaje in registrar(cliente, correo=correo)


@pytest.mark.parametrize(
    "contrasena, mensaje",
    [
        ("Clave1", "entre 8 y 64 caracteres"),
        ("x" * 60 + "Clave1", "entre 8 y 64 caracteres"),
        ("solamenteletras", "letras y números"),
        ("12345678", "letras y números"),
    ],
)
def test_contrasenas_invalidas(cliente, contrasena, mensaje):
    assert mensaje in registrar(cliente, contrasena=contrasena, confirmacion=contrasena)


def test_correo_duplicado_sin_importar_mayusculas(cliente, usuario):
    assert "Ya existe una cuenta" in registrar(cliente, correo="LAURA@Correo.com")


# --- Números en la cantidad de una operación -------------------------------------------------


@pytest.mark.parametrize(
    "cantidad, mensaje",
    [
        ("", "Escriba una cantidad válida"),
        ("abc", "Escriba un número válido"),
        ("NaN", "Escriba un número válido"),
        ("-0.5", "mayor que cero"),
        ("0", "mayor que cero"),
        ("0.000000001", "mayor que cero"),
        ("2000000000", "La cantidad máxima es 1.000.000.000"),
    ],
)
def test_cantidades_invalidas_en_el_formulario(cliente_con_sesion, cantidad, mensaje):
    respuesta = cliente_con_sesion.post(
        "/mercado/BTC", data={"tipo": "COMPRA", "cantidad": cantidad}
    )
    assert mensaje in respuesta.get_data(as_text=True)


def test_cantidad_con_mas_de_ocho_decimales(cliente_con_sesion):
    respuesta = cliente_con_sesion.post(
        "/mercado/BTC", data={"tipo": "COMPRA", "cantidad": "0.123456789"}
    )
    assert "máximo 8 decimales" in respuesta.get_data(as_text=True)


# --- Búsqueda del mercado --------------------------------------------------------------------


def test_busqueda_por_nombre_parcial(cliente_con_sesion):
    texto = cliente_con_sesion.get("/mercado/?q=bit").get_data(as_text=True)
    assert "Bitcoin" in texto and "Ethereum" not in texto


def test_busqueda_con_caracteres_especiales(cliente_con_sesion):
    texto = cliente_con_sesion.get("/mercado/?q=%27%20OR%201%3D1").get_data(as_text=True)
    assert "Use solo letras, números y espacios." in texto


def test_busqueda_demasiado_larga(cliente_con_sesion):
    texto = cliente_con_sesion.get("/mercado/?q=" + "a" * 21).get_data(as_text=True)
    assert "máximo 20 caracteres" in texto


# --- Fechas en el filtro del historial -------------------------------------------------------


@pytest.fixture
def operaciones_en_fechas(usuario, btc):
    """Tres compras con fechas conocidas: 1, 10 y 20 de noviembre de 2026."""
    for dia in (1, 10, 20):
        operacion = comprar(usuario.id_usuario, btc.id_cripto, Decimal("0.001"))
        operacion.fecha = datetime(2026, 11, dia, 9, 30)
    db.session.commit()


def test_filtro_por_rango_de_fechas(cliente_con_sesion, operaciones_en_fechas):
    texto = cliente_con_sesion.get("/historial?desde=2026-11-05&hasta=2026-11-20").get_data(
        as_text=True
    )
    assert "2 operación(es)" in texto
    assert "20/11/2026" in texto and "01/11/2026" not in texto


def test_filtro_por_tipo(cliente_con_sesion, operaciones_en_fechas):
    texto = cliente_con_sesion.get("/historial?tipo=VENTA").get_data(as_text=True)
    assert "No hay operaciones con ese filtro." in texto


@pytest.mark.parametrize(
    "parametros, mensaje",
    [
        ("desde=2026-11-20&hasta=2026-11-01", "debe ser igual o posterior a la inicial"),
        (f"desde={date.today() + timedelta(days=1)}", "no puede ser futura"),
        ("desde=2026-02-30", "La fecha no es válida"),
        ("hasta=hoy", "La fecha no es válida"),
    ],
)
def test_fechas_invalidas(cliente_con_sesion, operaciones_en_fechas, parametros, mensaje):
    texto = cliente_con_sesion.get(f"/historial?{parametros}").get_data(as_text=True)
    assert mensaje in texto


def test_las_operaciones_guardan_fecha_y_hora(usuario, btc):
    antes = datetime.now().replace(microsecond=0)
    operacion = comprar(usuario.id_usuario, btc.id_cripto, Decimal("0.001"))
    assert db.session.get(Operacion, operacion.id_operacion).fecha >= antes
