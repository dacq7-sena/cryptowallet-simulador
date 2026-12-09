"""Modelos de datos del simulador.

Cada clase corresponde a una tabla de la base de datos cryptowallet_educativa, diseñada en
el modelo físico del proyecto (scripts de la carpeta sql/). Los nombres de tablas y columnas
son los mismos del diagrama de clases y del modelo relacional.
"""

from datetime import datetime
from decimal import Decimal

from werkzeug.security import check_password_hash, generate_password_hash

from app.extensiones import db

# Saldo simulado con el que empieza cada usuario (USD).
SALDO_INICIAL = Decimal("10000.00")


class Usuario(db.Model):
    """Persona registrada en la plataforma, con su saldo educativo disponible."""

    __tablename__ = "usuario"

    id_usuario = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(80), nullable=False)
    correo = db.Column(db.String(120), nullable=False, unique=True)
    contrasena = db.Column(db.String(255), nullable=False)
    saldo_educativo = db.Column(db.Numeric(14, 2), nullable=False, default=SALDO_INICIAL)
    fecha_registro = db.Column(db.DateTime, nullable=False, default=datetime.now)

    # Relación 1:1 con el portafolio y 1:N con las operaciones.
    portafolio = db.relationship(
        "Portafolio", back_populates="usuario", uselist=False, cascade="all, delete-orphan"
    )
    operaciones = db.relationship(
        "Operacion",
        back_populates="usuario",
        cascade="all, delete-orphan",
        order_by="Operacion.fecha.desc()",
    )

    def establecer_contrasena(self, contrasena: str) -> None:
        """Guarda la contraseña cifrada; nunca se almacena en texto plano."""
        self.contrasena = generate_password_hash(contrasena)

    def verificar_contrasena(self, contrasena: str) -> bool:
        """Compara una contraseña escrita con el valor cifrado guardado."""
        try:
            return check_password_hash(self.contrasena, contrasena)
        except ValueError:
            # El valor guardado no es un hash válido (por ejemplo, datos de prueba antiguos).
            return False


class Portafolio(db.Model):
    """Conjunto de criptomonedas que posee un usuario."""

    __tablename__ = "portafolio"

    id_portafolio = db.Column(db.Integer, primary_key=True)
    id_usuario = db.Column(
        db.Integer, db.ForeignKey("usuario.id_usuario"), nullable=False, unique=True
    )
    # Valor en USD de las criptomonedas del portafolio, recalculado tras cada operación.
    valor_total = db.Column(db.Numeric(14, 2), nullable=False, default=Decimal("0.00"))

    usuario = db.relationship("Usuario", back_populates="portafolio")
    posiciones = db.relationship(
        "Posicion", back_populates="portafolio", cascade="all, delete-orphan"
    )


class Criptomoneda(db.Model):
    """Criptomoneda disponible para simular operaciones."""

    __tablename__ = "criptomoneda"

    id_cripto = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(60), nullable=False)
    simbolo = db.Column(db.String(10), nullable=False, unique=True)
    precio_actual = db.Column(db.Numeric(18, 8), nullable=False)


class Posicion(db.Model):
    """Cantidad que un portafolio tiene de una criptomoneda."""

    __tablename__ = "posicion"
    __table_args__ = (
        db.UniqueConstraint("id_portafolio", "id_cripto", name="uq_posicion_portafolio_cripto"),
    )

    id_posicion = db.Column(db.Integer, primary_key=True)
    id_portafolio = db.Column(
        db.Integer, db.ForeignKey("portafolio.id_portafolio"), nullable=False
    )
    id_cripto = db.Column(db.Integer, db.ForeignKey("criptomoneda.id_cripto"), nullable=False)
    cantidad = db.Column(db.Numeric(24, 8), nullable=False)

    portafolio = db.relationship("Portafolio", back_populates="posiciones")
    criptomoneda = db.relationship("Criptomoneda")

    @property
    def valor_usd(self) -> Decimal:
        """Valor de la posición al precio actual de la criptomoneda."""
        return self.cantidad * self.criptomoneda.precio_actual


class Operacion(db.Model):
    """Compra o venta simulada que queda en el historial del usuario."""

    __tablename__ = "operacion"

    id_operacion = db.Column(db.Integer, primary_key=True)
    id_usuario = db.Column(db.Integer, db.ForeignKey("usuario.id_usuario"), nullable=False)
    id_cripto = db.Column(db.Integer, db.ForeignKey("criptomoneda.id_cripto"), nullable=False)
    tipo = db.Column(db.Enum("COMPRA", "VENTA", name="tipo_operacion"), nullable=False)
    cantidad = db.Column(db.Numeric(24, 8), nullable=False)
    precio_unitario = db.Column(db.Numeric(18, 8), nullable=False)
    fecha = db.Column(db.DateTime, nullable=False, default=datetime.now)

    usuario = db.relationship("Usuario", back_populates="operaciones")
    criptomoneda = db.relationship("Criptomoneda")

    @property
    def total_usd(self) -> Decimal:
        """Monto total de la operación en USD."""
        return self.cantidad * self.precio_unitario
