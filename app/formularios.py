"""Formularios web con validación (Flask-WTF).

Flask-WTF agrega a cada formulario POST un token CSRF oculto y valida los datos en el
servidor, aunque el navegador también tenga validaciones HTML: nunca se confía solo en las
validaciones del navegador, porque se pueden saltar.
"""

from datetime import date

from flask_wtf import FlaskForm
from wtforms import (
    DateField,
    DecimalField,
    EmailField,
    HiddenField,
    PasswordField,
    SelectField,
    StringField,
)
from wtforms.fields.choices import SelectChoice
from wtforms.validators import (
    DataRequired,
    Email,
    InputRequired,
    EqualTo,
    Length,
    NumberRange,
    Optional,
    Regexp,
    StopValidation,
    ValidationError,
)

# Letras (con tildes y ñ), espacios, apóstrofo, punto y guion: "María José O'Neil-Ríos".
PATRON_NOMBRE = r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ][A-Za-zÁÉÍÓÚÜÑáéíóúüñ .'-]*$"
# Al menos una letra y un número.
PATRON_CONTRASENA = r"^(?=.*[A-Za-zÁÉÍÓÚÑáéíóúñ])(?=.*\d).+$"
# Búsqueda del mercado: letras, números y espacios.
PATRON_BUSQUEDA = r"^[A-Za-z0-9ÁÉÍÓÚÑáéíóúñ ]*$"
# Límite por operación: evita cifras absurdas y desbordes al redondear.
CANTIDAD_MAXIMA = 1_000_000_000
MENSAJE_FECHA_INVALIDA = "La fecha no es válida (use el formato AAAA-MM-DD)."


def numero_finito(_formulario, campo):
    """Rechaza valores como NaN o Infinity, que Decimal acepta pero no son cantidades."""
    if campo.data is None:
        # El texto no era un número: ya quedó el mensaje de conversión; no se valida más.
        raise StopValidation()
    if not campo.data.is_finite():
        # StopValidation corta la cadena: NumberRange no puede comparar NaN.
        raise StopValidation("Escriba un número válido, por ejemplo 0.005")


class FormularioIngreso(FlaskForm):
    correo = EmailField(
        "Correo electrónico",
        validators=[
            DataRequired("Escriba su correo."),
            Email("El correo no tiene un formato válido."),
        ],
    )
    contrasena = PasswordField("Contraseña", validators=[DataRequired("Escriba su contraseña.")])


class FormularioRegistro(FlaskForm):
    nombre = StringField(
        "Nombre completo",
        validators=[
            DataRequired("Escriba su nombre."),
            Length(min=3, max=80, message="El nombre debe tener entre 3 y 80 caracteres."),
            Regexp(PATRON_NOMBRE, message="El nombre solo puede tener letras y espacios."),
        ],
    )
    correo = EmailField(
        "Correo electrónico",
        validators=[
            DataRequired("Escriba su correo."),
            Email("El correo no tiene un formato válido."),
            Length(max=120, message="El correo no puede tener más de 120 caracteres."),
        ],
    )
    contrasena = PasswordField(
        "Contraseña",
        validators=[
            DataRequired("Escriba una contraseña."),
            Length(min=8, max=64, message="La contraseña debe tener entre 8 y 64 caracteres."),
            Regexp(PATRON_CONTRASENA, message="La contraseña debe tener letras y números."),
        ],
    )
    confirmacion = PasswordField(
        "Confirmar contraseña",
        validators=[
            DataRequired("Confirme la contraseña."),
            EqualTo("contrasena", message="Las contraseñas no coinciden."),
        ],
    )


class FormularioOperacion(FlaskForm):
    """Compra o venta de una criptomoneda: el tipo viene del botón que se pulsa."""

    tipo = HiddenField(validators=[DataRequired()])
    cantidad = DecimalField(
        "Cantidad",
        places=None,
        invalid_value_message="Escriba un número válido, por ejemplo 0.005",
        validators=[
            InputRequired(message="Escriba una cantidad válida, por ejemplo 0.005"),
            numero_finito,
            NumberRange(min=0.00000001, message="La cantidad debe ser mayor que cero."),
            NumberRange(max=CANTIDAD_MAXIMA, message="La cantidad máxima es 1.000.000.000."),
        ],
    )


class FormularioBusqueda(FlaskForm):
    """Buscador del mercado. Va por GET, así que no lleva token CSRF."""

    class Meta:
        csrf = False

    q = StringField(
        "Buscar",
        validators=[
            Optional(),
            Length(max=20, message="La búsqueda admite máximo 20 caracteres."),
            Regexp(PATRON_BUSQUEDA, message="Use solo letras, números y espacios."),
        ],
    )


class FormularioFiltroHistorial(FlaskForm):
    """Filtro del historial por tipo de operación y rango de fechas (GET)."""

    class Meta:
        csrf = False

    tipo = SelectField(
        "Tipo",
        choices=[
            SelectChoice("", "Todas"),
            SelectChoice("COMPRA", "Compras"),
            SelectChoice("VENTA", "Ventas"),
        ],
        validators=[Optional()],
    )
    desde = DateField(
        "Desde", validators=[Optional()], invalid_value_message=MENSAJE_FECHA_INVALIDA
    )
    hasta = DateField(
        "Hasta", validators=[Optional()], invalid_value_message=MENSAJE_FECHA_INVALIDA
    )

    def validate_desde(self, campo):
        if campo.data and campo.data > date.today():
            raise ValidationError("La fecha inicial no puede ser futura.")

    def validate_hasta(self, campo):
        if campo.data and campo.data > date.today():
            raise ValidationError("La fecha final no puede ser futura.")
        if campo.data and self.desde.data and self.desde.data > campo.data:
            raise ValidationError("La fecha final debe ser igual o posterior a la inicial.")


class FormularioVacio(FlaskForm):
    """Formulario sin campos: solo aporta el token CSRF (por ejemplo, para cerrar sesión)."""
