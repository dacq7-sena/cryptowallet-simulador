"""Comandos de consola para preparar la base de datos.

    flask --app app demo                  # contraseña Demo2026 para la usuaria de prueba
    flask --app app crear-tablas          # crea las tablas si no existen (sin los scripts SQL)
"""

import click
from flask import Flask

from app.extensiones import db
from app.servicios.usuarios import buscar_por_correo

CORREO_DEMO = "laura.gomez@correo.com"
CONTRASENA_DEMO = "Demo2026"


def registrar_comandos(app: Flask) -> None:
    @app.cli.command("demo")
    def asignar_contrasena_demo():
        """Asigna la contraseña Demo2026 a la usuaria de prueba de los scripts SQL."""
        usuaria = buscar_por_correo(CORREO_DEMO)
        if usuaria is None:
            raise click.ClickException(
                "No existe la usuaria de prueba. Ejecute antes sql/03_datos_prueba.sql."
            )
        usuaria.establecer_contrasena(CONTRASENA_DEMO)
        db.session.commit()
        click.echo(f"Listo. Ingrese con {CORREO_DEMO} / {CONTRASENA_DEMO}")

    @app.cli.command("crear-tablas")
    def crear_tablas():
        """Crea las tablas del simulador a partir de los modelos."""
        db.create_all()
        click.echo("Tablas creadas.")
