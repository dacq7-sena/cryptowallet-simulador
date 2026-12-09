"""Formularios web con validación (Flask-WTF).

Flask-WTF agrega a cada formulario un token CSRF oculto y valida los datos en el servidor,
aunque el navegador también tenga validaciones HTML.
"""

from flask_wtf import FlaskForm
from wtforms import DecimalField, EmailField, HiddenField, PasswordField, StringField
from wtforms.validators import DataRequired, Email, EqualTo, Length, NumberRange


class FormularioIngreso(FlaskForm):
    correo = EmailField("Correo electrónico", validators=[DataRequired(), Email()])
    contrasena = PasswordField("Contraseña", validators=[DataRequired()])


class FormularioRegistro(FlaskForm):
    nombre = StringField("Nombre completo", validators=[DataRequired(), Length(max=80)])
    correo = EmailField(
        "Correo electrónico", validators=[DataRequired(), Email(), Length(max=120)]
    )
    contrasena = PasswordField(
        "Contraseña",
        validators=[DataRequired(), Length(min=8, message="Mínimo 8 caracteres.")],
    )
    confirmacion = PasswordField(
        "Confirmar contraseña",
        validators=[
            DataRequired(),
            EqualTo("contrasena", message="Las contraseñas no coinciden."),
        ],
    )


class FormularioOperacion(FlaskForm):
    """Compra o venta de una criptomoneda: el tipo viene del botón que se pulsa."""

    tipo = HiddenField(validators=[DataRequired()])
    cantidad = DecimalField(
        "Cantidad",
        places=None,
        validators=[
            DataRequired(message="Escriba una cantidad válida."),
            NumberRange(min=0.00000001, message="La cantidad mínima es 0,00000001."),
        ],
    )


class FormularioVacio(FlaskForm):
    """Formulario sin campos: solo aporta el token CSRF (por ejemplo, para cerrar sesión)."""
