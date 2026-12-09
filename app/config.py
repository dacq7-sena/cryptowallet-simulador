"""Configuración de la aplicación.

Los valores sensibles (clave secreta y conexión a la base de datos) se leen de variables de
entorno o del archivo .env, para no dejarlos escritos en el código.
"""

import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    """Configuración base usada en desarrollo y producción."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "clave-solo-para-desarrollo")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "mysql+pymysql://root:@localhost:3306/cryptowallet_educativa?charset=utf8mb4",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Verifica la conexión antes de usarla, por si MySQL la cerró por inactividad.
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}


class ConfigPruebas(Config):
    """Configuración de las pruebas automáticas: base de datos SQLite en memoria."""

    TESTING = True
    SECRET_KEY = "clave-de-pruebas"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_ENGINE_OPTIONS = {}
    WTF_CSRF_ENABLED = False
