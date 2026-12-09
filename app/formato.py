"""Formato de números para mostrar al usuario (convención colombiana)."""

from decimal import Decimal


def formatear_usd(valor: Decimal) -> str:
    """Monto en dólares con punto de miles y coma decimal: 1234.5 -> "1.234,50"."""
    return f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def formatear_cantidad(valor: Decimal) -> str:
    """Cantidad de criptomoneda sin ceros sobrantes: 0.50000000 -> "0,5"."""
    texto = format(Decimal(valor).normalize(), "f")
    return texto.replace(".", ",")
