# CryptoWallet Educativa – Simulador de inversión (Flask)

Evidencias **GA7-220501096-AA3-EV01** (codificación del módulo) y **GA7-220501096-AA3-EV02** (módulo codificado y probado)
Aprendiz: Diego Alejandro Correa Quiroz · Ficha 3336218 · Tecnólogo en Análisis y Desarrollo de Software (SENA)

Módulo web del **simulador de compra y venta** de CryptoWallet Educativa, la plataforma para aprender a invertir en criptomonedas con un saldo ficticio de USD 10.000, sin arriesgar dinero real. El usuario se registra, consulta el mercado, compra y vende criptomonedas al precio actual y sigue el resultado de sus decisiones en su portafolio y en su historial de operaciones.

![Portafolio](docs/capturas/hu06_portafolio.jpg)

## Tecnologías

| Necesidad | Herramienta |
|---|---|
| Framework web | **Flask 3.1** (Python), con *Application Factory* y *Blueprints* |
| Almacenamiento de datos | **MySQL 8** a través de **SQLAlchemy 2.0** (ORM) y Flask-SQLAlchemy, con el driver PyMySQL |
| Formularios y seguridad | Flask-WTF (validación en el servidor y protección CSRF); contraseñas cifradas con Werkzeug |
| Vistas | Plantillas Jinja2 con herencia (`base.html`) y macros |
| Pruebas | pytest (47 pruebas automáticas) |
| Estándar de codificación | PEP 8, verificado con **Black** (formato) y **Flake8** (estilo) |

La selección corresponde al plan de trabajo del proyecto (GA7-AA1-EV01): Python con Flask para el backend, MySQL para los datos y arquitectura MVC.

## Relación con los artefactos del proyecto

| Artefacto | Cómo se refleja |
|---|---|
| Modelo de base de datos (GA6-AA2) | `app/modelos.py` mapea las tablas `usuario`, `portafolio`, `criptomoneda`, `posicion` y `operacion` con los mismos nombres de columnas. Los scripts están en `sql/`. |
| Diagrama de clases | Clases `Usuario`, `Portafolio`, `Criptomoneda`, `Posicion` y `Operacion` con sus relaciones 1:1 y 1:N. |
| Historias de usuario | HU-01 a HU-07 (requisitos RF01 a RF07): registro, ingreso, mercado con buscador, detalle, compra y venta con confirmación, portafolio e historial con filtro. |
| Prototipos y diseño (GA6-AA3) | Misma guía de estilo: menú oscuro, azul para acciones y verde y rojo solo para estados. |
| Restricciones CHECK | Las reglas de saldo y cantidades no negativas también se validan en el servicio antes de guardar. |

## Historias de usuario cubiertas

| HU | Requisito | Funcionalidad | Ruta |
|---|---|---|---|
| HU-01 | RF01 | Registro con saldo educativo de USD 10.000 y portafolio vacío | `/registro` |
| HU-02 | RF02 | Inicio y cierre de sesión; páginas protegidas | `/ingresar`, `/salir` |
| HU-03 | RF03 | Mercado con precios y buscador por nombre o símbolo (GET) | `/mercado/?q=bit` |
| HU-04 | RF04 | Detalle de una criptomoneda: precio, saldo y cantidad que se tiene | `/mercado/BTC` |
| HU-05 | RF05 | Compra y venta simulada con total estimado y ventana de confirmación | `/mercado/BTC` (POST) |
| HU-06 | RF06 | Portafolio: saldo, valor en criptomonedas, patrimonio y ganancia | `/portafolio` |
| HU-07 | RF07 | Historial de operaciones con filtro por tipo y rango de fechas (GET) | `/historial?tipo=COMPRA&desde=...` |

## Validaciones

| Dato | Validaciones |
|---|---|
| Nombre (texto) | Obligatorio; de 3 a 80 caracteres; solo letras (con tildes y ñ), espacios, apóstrofo, punto y guion. Se rechazan números, `<script>` y otros caracteres especiales. |
| Correo | Obligatorio; formato válido; máximo 120 caracteres; no se puede repetir (sin importar mayúsculas). |
| Contraseña | De 8 a 64 caracteres; debe tener letras y números; la confirmación debe coincidir. Se guarda cifrada. |
| Cantidad (número) | Obligatoria y numérica; mayor que cero; máximo 8 decimales; máximo 1.000.000.000; se rechazan `NaN` e `Infinity`. |
| Saldo y tenencia | No se puede comprar por más del saldo ni vender más de lo que se tiene. |
| Búsqueda | Máximo 20 caracteres; solo letras, números y espacios. |
| Fechas del historial | Formato AAAA-MM-DD válido (se rechaza 2026-02-30); no pueden ser futuras; la final debe ser igual o posterior a la inicial. |

Todas las validaciones se hacen en el servidor (Flask-WTF y la capa de servicios), aunque el navegador también tenga controles HTML. Los formularios POST llevan token CSRF y la base de datos se consulta con parámetros a través del ORM, lo que evita la inyección SQL.

## Reglas de negocio del simulador

Están en `app/servicios/simulador.py`, separadas de las rutas para poder probarlas solas:

- La cantidad debe ser mayor que cero y tener máximo 8 decimales.
- Una compra no puede superar el saldo educativo disponible.
- Solo se puede vender lo que se tiene en el portafolio. Si se vende todo, la posición desaparece.
- Cada operación actualiza en **una sola transacción** el saldo, la posición, el historial y el valor del portafolio. Si algo falla, se deshace todo (`rollback`).
- En MySQL, la fila del usuario se bloquea durante la operación (`SELECT ... FOR UPDATE`) para que dos compras simultáneas no gasten el mismo saldo.

## Estructura

```
cryptowallet-simulador/
├── app/
│   ├── __init__.py          Fábrica de la aplicación (create_app) y filtros de formato
│   ├── config.py            Configuración desde variables de entorno (.env)
│   ├── extensiones.py       SQLAlchemy y CSRF
│   ├── modelos.py           Modelos ORM (tablas de MySQL)
│   ├── formularios.py       Formularios con validación (Flask-WTF)
│   ├── formato.py           Formato colombiano de números (1.234,50)
│   ├── comandos.py          Comandos de consola: demo, crear-tablas
│   ├── servicios/           Lógica de negocio: simulador.py, usuarios.py
│   ├── rutas/               Blueprints: auth.py, mercado.py, portafolio.py
│   ├── templates/           Plantillas Jinja2
│   └── static/css/          Estilos
├── tests/                   Pruebas automáticas con pytest
├── sql/                     Scripts de la base de datos
├── docs/capturas/           Capturas de las historias de usuario
├── requirements.txt         Dependencias de la aplicación
├── requirements-dev.txt     Dependencias de desarrollo (pytest, black, flake8)
├── pyproject.toml, .flake8  Configuración del estándar de codificación
└── .env.example             Plantilla de variables de entorno
```

## Estándar de codificación y comentarios

- **PEP 8** con líneas de máximo 99 caracteres. `black --check .` y `flake8` pasan sin observaciones.
- **Nombres:** módulos y funciones en `snake_case` (`resumir_portafolio`, `login_requerido`), clases en `PascalCase` (`FormularioOperacion`, `OperacionInvalida`), constantes en `MAYÚSCULAS` (`SALDO_INICIAL`), y funciones internas con guion bajo inicial (`_validar_cantidad`).
- **Comentarios:** cada módulo empieza con un *docstring* que explica su propósito; las funciones públicas documentan sus parámetros, su retorno y sus errores; los comentarios en línea explican el **porqué** de las decisiones (transacciones, bloqueo de filas, CSRF, patrón Post/Redirect/Get). Las plantillas tienen comentarios Jinja `{# #}`.
- **Tipado:** anotaciones de tipo en las funciones (`def comprar(id_usuario: int, ...) -> Operacion`).
- Los secretos no están en el código: se leen de `.env`, que Git ignora.

## Instalación y ejecución

Requisitos: Python 3.11+ y MySQL 8.

```bash
# 1. Entorno virtual y dependencias
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt

# 2. Base de datos (scripts en orden)
mysql -u root -p < sql/01_cryptowallet_educativa_modelo_fisico.sql
mysql -u root -p cryptowallet_educativa < sql/02_restricciones_check.sql
mysql -u root -p cryptowallet_educativa < sql/03_datos_prueba.sql

# 3. Variables de entorno: copiar la plantilla y poner usuario y clave de MySQL
cp .env.example .env

# 4. Contraseña de la usuaria de prueba y arranque
flask --app app demo
flask --app app run --debug
```

Abrir http://127.0.0.1:5000 e ingresar con **laura.gomez@correo.com / Demo2026**, o crear una cuenta nueva.

## Pruebas

```bash
pytest          # 47 pruebas: reglas del simulador, rutas y validaciones (SQLite en memoria)
black --check .
flake8
```

Además se probó el módulo con MySQL (MariaDB 10.11) recorriendo en el navegador cada historia de usuario y cada validación. Las capturas de las historias de usuario están en `docs/capturas/`, y el documento de pruebas de la evidencia AA3-EV02 incluye también las capturas de las validaciones.
