"""Pruebas de las rutas: sesión, formularios y flujo de compra y venta en la web."""


def test_paginas_protegidas_piden_sesion(cliente):
    respuesta = cliente.get("/portafolio")
    assert respuesta.status_code == 302
    assert "/ingresar" in respuesta.headers["Location"]


def test_registro_crea_cuenta_e_inicia_sesion(cliente, app):
    respuesta = cliente.post(
        "/registro",
        data={
            "nombre": "Andrés Pérez",
            "correo": "andres@correo.com",
            "contrasena": "Clave2026",
            "confirmacion": "Clave2026",
        },
        follow_redirects=True,
    )
    assert "Cuenta creada" in respuesta.get_data(as_text=True)
    assert "USD 10.000,00" in respuesta.get_data(as_text=True)


def test_ingreso_con_contrasena_incorrecta(cliente, usuario):
    respuesta = cliente.post(
        "/ingresar", data={"correo": "laura@correo.com", "contrasena": "otra-clave"}
    )
    assert "Correo o contraseña incorrectos" in respuesta.get_data(as_text=True)


def test_compra_y_venta_desde_el_formulario(cliente_con_sesion):
    compra = cliente_con_sesion.post(
        "/mercado/BTC", data={"tipo": "COMPRA", "cantidad": "0.01"}, follow_redirects=True
    )
    assert "Compró 0,01 BTC por USD 972,50" in compra.get_data(as_text=True)

    venta = cliente_con_sesion.post(
        "/mercado/BTC", data={"tipo": "VENTA", "cantidad": "0.02"}, follow_redirects=True
    )
    assert "No puede vender 0,02 BTC" in venta.get_data(as_text=True)

    historial = cliente_con_sesion.get("/historial").get_data(as_text=True)
    assert "Compra" in historial and "972,50" in historial


def test_criptomoneda_inexistente_responde_404(cliente_con_sesion):
    assert cliente_con_sesion.get("/mercado/XYZ").status_code == 404
