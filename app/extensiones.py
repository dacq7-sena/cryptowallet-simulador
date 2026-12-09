"""Extensiones de Flask compartidas por toda la aplicación.

Se crean aquí sin aplicación asociada y se inicializan en create_app(), para evitar
importaciones circulares entre los módulos.
"""

from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect

# ORM para trabajar con las tablas de MySQL como clases de Python.
db = SQLAlchemy()

# Protección contra falsificación de peticiones (CSRF) en todos los formularios POST.
csrf = CSRFProtect()
