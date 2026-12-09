"""Reglas de negocio del simulador de compra y venta.

Este módulo no conoce Flask ni HTML: recibe datos, aplica las reglas y guarda los cambios.
Así las reglas se pueden probar de forma aislada (ver tests/test_simulador.py).

Reglas (historias de usuario "Simular compra" y "Simular venta"):
- La cantidad debe ser mayor que cero, tener máximo 8 decimales y no superar 1.000.000.000.
- Para comprar, el total no puede superar el saldo educativo disponible.
- Solo se puede vender lo que se tiene en el portafolio.
- Cada operación actualiza saldo, posición, historial y valor del portafolio en una sola
  transacción: o se guarda todo o no se guarda nada.
"""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from app.extensiones import db
from app.formato import formatear_cantidad, formatear_usd
from app.modelos import SALDO_INICIAL, Criptomoneda, Operacion, Portafolio, Posicion, Usuario

CENTAVO = Decimal("0.01")
CANTIDAD_MINIMA = Decimal("0.00000001")
CANTIDAD_MAXIMA = Decimal("1000000000")


class OperacionInvalida(Exception):
    """La operación no cumple una regla de negocio; el mensaje se muestra al usuario."""


@dataclass(frozen=True)
class ResumenPortafolio:
    """Datos que se muestran en la página del portafolio."""

    saldo_disponible: Decimal
    valor_criptomonedas: Decimal
    patrimonio_total: Decimal
    ganancia: Decimal
    rentabilidad_porcentaje: Decimal
    posiciones: list


def comprar(id_usuario: int, id_cripto: int, cantidad: Decimal) -> Operacion:
    """Simula la compra de una criptomoneda al precio actual.

    Args:
        id_usuario: usuario que compra.
        id_cripto: criptomoneda que se compra.
        cantidad: unidades de la criptomoneda (por ejemplo 0.005 BTC).

    Returns:
        La operación registrada en el historial.

    Raises:
        OperacionInvalida: si la cantidad no es válida o el saldo no alcanza.
    """
    cantidad = _validar_cantidad(cantidad)
    try:
        # with_for_update bloquea la fila del usuario en MySQL mientras dura la transacción,
        # para que dos compras simultáneas no gasten el mismo saldo.
        usuario = _obtener_usuario(id_usuario)
        criptomoneda = _obtener_criptomoneda(id_cripto)
        total = _redondear_usd(cantidad * criptomoneda.precio_actual)

        if total < CENTAVO:
            raise OperacionInvalida("El total de la compra debe ser de al menos USD 0,01.")
        if total > usuario.saldo_educativo:
            raise OperacionInvalida(
                f"Saldo insuficiente: la compra cuesta USD {formatear_usd(total)} y tiene "
                f"USD {formatear_usd(usuario.saldo_educativo)} disponibles."
            )

        usuario.saldo_educativo -= total
        posicion = _obtener_o_crear_posicion(usuario.portafolio, criptomoneda)
        posicion.cantidad += cantidad
        operacion = _registrar_operacion(usuario, criptomoneda, "COMPRA", cantidad)
        _recalcular_valor_portafolio(usuario.portafolio)

        db.session.commit()
        return operacion
    except Exception:
        # Ante cualquier error se deshacen todos los cambios de la transacción.
        db.session.rollback()
        raise


def vender(id_usuario: int, id_cripto: int, cantidad: Decimal) -> Operacion:
    """Simula la venta de una criptomoneda que el usuario tiene en su portafolio.

    Raises:
        OperacionInvalida: si la cantidad no es válida o supera la que tiene el usuario.
    """
    cantidad = _validar_cantidad(cantidad)
    try:
        usuario = _obtener_usuario(id_usuario)
        criptomoneda = _obtener_criptomoneda(id_cripto)
        posicion = _buscar_posicion(usuario.portafolio, criptomoneda)
        disponible = posicion.cantidad if posicion else Decimal("0")

        if cantidad > disponible:
            raise OperacionInvalida(
                f"No puede vender {formatear_cantidad(cantidad)} {criptomoneda.simbolo}: "
                f"tiene {formatear_cantidad(disponible)} en su portafolio."
            )

        usuario.saldo_educativo += _redondear_usd(cantidad * criptomoneda.precio_actual)
        posicion.cantidad -= cantidad
        if posicion.cantidad == 0:
            # Si vendió todo, la posición deja de existir en el portafolio.
            db.session.delete(posicion)
        operacion = _registrar_operacion(usuario, criptomoneda, "VENTA", cantidad)
        db.session.flush()
        _recalcular_valor_portafolio(usuario.portafolio)

        db.session.commit()
        return operacion
    except Exception:
        db.session.rollback()
        raise


def resumir_portafolio(usuario: Usuario) -> ResumenPortafolio:
    """Calcula el estado del portafolio con los precios actuales."""
    posiciones = sorted(
        usuario.portafolio.posiciones, key=lambda posicion: posicion.valor_usd, reverse=True
    )
    valor_criptomonedas = _redondear_usd(sum((p.valor_usd for p in posiciones), Decimal("0")))
    patrimonio = usuario.saldo_educativo + valor_criptomonedas
    ganancia = patrimonio - SALDO_INICIAL
    rentabilidad = (ganancia / SALDO_INICIAL * 100).quantize(CENTAVO, ROUND_HALF_UP)
    return ResumenPortafolio(
        saldo_disponible=usuario.saldo_educativo,
        valor_criptomonedas=valor_criptomonedas,
        patrimonio_total=patrimonio,
        ganancia=ganancia,
        rentabilidad_porcentaje=rentabilidad,
        posiciones=posiciones,
    )


# ---------------------------------------------------------------------------
# Funciones auxiliares (privadas del módulo)
# ---------------------------------------------------------------------------


def _validar_cantidad(cantidad: Decimal) -> Decimal:
    """Verifica que la cantidad sea positiva y tenga máximo 8 decimales."""
    if cantidad is None or not cantidad.is_finite() or cantidad <= 0:
        raise OperacionInvalida("La cantidad debe ser mayor que cero.")
    if cantidad > CANTIDAD_MAXIMA:
        raise OperacionInvalida("La cantidad máxima por operación es 1.000.000.000.")
    if cantidad != cantidad.quantize(CANTIDAD_MINIMA):
        raise OperacionInvalida("La cantidad admite máximo 8 decimales.")
    return cantidad


def _obtener_usuario(id_usuario: int) -> Usuario:
    usuario = db.session.get(Usuario, id_usuario, with_for_update=True)
    if usuario is None or usuario.portafolio is None:
        raise OperacionInvalida("El usuario no existe o no tiene portafolio.")
    return usuario


def _obtener_criptomoneda(id_cripto: int) -> Criptomoneda:
    criptomoneda = db.session.get(Criptomoneda, id_cripto)
    if criptomoneda is None:
        raise OperacionInvalida("La criptomoneda seleccionada no existe.")
    return criptomoneda


def _buscar_posicion(portafolio: Portafolio, criptomoneda: Criptomoneda) -> Posicion | None:
    return db.session.execute(
        db.select(Posicion).filter_by(
            id_portafolio=portafolio.id_portafolio, id_cripto=criptomoneda.id_cripto
        )
    ).scalar_one_or_none()


def _obtener_o_crear_posicion(portafolio: Portafolio, criptomoneda: Criptomoneda) -> Posicion:
    posicion = _buscar_posicion(portafolio, criptomoneda)
    if posicion is None:
        posicion = Posicion(portafolio=portafolio, criptomoneda=criptomoneda, cantidad=0)
        db.session.add(posicion)
    return posicion


def _registrar_operacion(
    usuario: Usuario, criptomoneda: Criptomoneda, tipo: str, cantidad: Decimal
) -> Operacion:
    operacion = Operacion(
        usuario=usuario,
        criptomoneda=criptomoneda,
        tipo=tipo,
        cantidad=cantidad,
        precio_unitario=criptomoneda.precio_actual,
    )
    db.session.add(operacion)
    return operacion


def _recalcular_valor_portafolio(portafolio: Portafolio) -> None:
    """Actualiza valor_total con la suma de las posiciones a precio actual."""
    db.session.flush()
    valor = sum((p.valor_usd for p in portafolio.posiciones if p.cantidad > 0), Decimal("0"))
    portafolio.valor_total = _redondear_usd(valor)


def _redondear_usd(valor: Decimal) -> Decimal:
    return Decimal(valor).quantize(CENTAVO, ROUND_HALF_UP)
