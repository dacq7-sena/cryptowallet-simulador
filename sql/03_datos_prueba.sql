-- =====================================================================
-- 03 - Datos de prueba de CryptoWallet Educativa
-- Ejecutar después de 01 (modelo físico) y 02 (restricciones CHECK)
-- Autor: Diego Alejandro Correa Quiroz - Ficha 3336218
-- =====================================================================
SET NAMES utf8mb4;
USE `cryptowallet_educativa`;

-- Catálogo de criptomonedas (precios de referencia; la aplicación los actualiza desde la API de CoinGecko)
INSERT INTO criptomoneda (nombre, simbolo, precio_actual) VALUES
  ('Bitcoin', 'BTC', 97250.00000000),
  ('Ethereum', 'ETH', 3610.50000000),
  ('Solana', 'SOL', 212.40000000),
  ('Cardano', 'ADA', 0.98000000),
  ('Tether', 'USDT', 1.00000000);

-- Usuarios (la contraseña se guarda cifrada con bcrypt; estos hashes son de ejemplo)
INSERT INTO usuario (nombre, correo, contrasena, saldo_educativo) VALUES
  ('Laura Gómez', 'laura.gomez@correo.com', '$2b$12$ejemploHashDeContrasenaNoReal0xxxxxxxxxxxxxxxxxxxx', 6697.00),
  ('Andrés Pérez', 'andres.perez@correo.com', '$2b$12$ejemploHashDeContrasenaNoReal1xxxxxxxxxxxxxxxxxxxx', 6635.00),
  ('Camila Ríos', 'camila.rios@correo.com', '$2b$12$ejemploHashDeContrasenaNoReal2xxxxxxxxxxxxxxxxxxxx', 8532.00);

-- Un portafolio por usuario (relación 1:1)
INSERT INTO portafolio (id_usuario, valor_total) VALUES
  (1, 3389.20),
  (2, 3594.00),
  (3, 1472.50);

-- Posiciones: cuánto tiene cada portafolio de cada criptomoneda
INSERT INTO posicion (id_portafolio, id_cripto, cantidad) VALUES
  (1, 1, 0.02000000),
  (1, 2, 0.40000000),
  (2, 3, 10.00000000),
  (2, 4, 1500.00000000),
  (3, 1, 0.01000000),
  (3, 5, 500.00000000);

-- Operaciones simuladas de compra y venta
INSERT INTO operacion (id_usuario, id_cripto, tipo, cantidad, precio_unitario, fecha) VALUES
  (1, 1, 'COMPRA', 0.02000000, 95400.00000000, '2026-11-03 09:15:00'),
  (1, 2, 'COMPRA', 0.50000000, 3520.00000000, '2026-11-05 14:40:00'),
  (1, 2, 'VENTA', 0.10000000, 3650.00000000, '2026-11-20 10:05:00'),
  (2, 3, 'COMPRA', 10.00000000, 198.50000000, '2026-11-08 16:22:00'),
  (2, 4, 'COMPRA', 1500.00000000, 0.92000000, '2026-11-12 11:30:00'),
  (3, 1, 'COMPRA', 0.01000000, 96800.00000000, '2026-11-15 08:50:00'),
  (3, 5, 'COMPRA', 500.00000000, 1.00000000, '2026-11-25 19:10:00');

-- Contenido educativo
INSERT INTO contenido_educativo (titulo, descripcion, categoria) VALUES
  ('¿Qué es una criptomoneda?', 'Conceptos básicos: qué es una criptomoneda, cómo se diferencia del dinero tradicional y para qué se usa.', 'BASICO'),
  ('Cómo funciona la blockchain', 'Bloques, cadenas, nodos y consenso explicados con ejemplos sencillos.', 'BASICO'),
  ('Wallets y seguridad', 'Tipos de billeteras, llaves privadas y buenas prácticas para proteger los fondos.', 'INTERMEDIO'),
  ('Volatilidad y gestión del riesgo', 'Por qué cambian los precios, diversificación y cómo no invertir más de lo que se puede perder.', 'INTERMEDIO'),
  ('Stablecoins y DeFi', 'Qué son las monedas estables y las finanzas descentralizadas, con sus ventajas y riesgos.', 'AVANZADO');

-- Consultas de contenido realizadas por los usuarios
INSERT INTO consulta (id_usuario, id_contenido, fecha) VALUES
  (1, 1, '2026-11-02 20:00:00'),
  (1, 3, '2026-11-04 21:15:00'),
  (2, 1, '2026-11-07 18:30:00'),
  (2, 4, '2026-11-10 19:45:00'),
  (3, 2, '2026-11-14 07:20:00'),
  (3, 5, '2026-11-24 22:05:00');
