-- =====================================================================
-- 02 - Restricciones CHECK de CryptoWallet Educativa
-- Complementa el script exportado desde MySQL Workbench (01), porque el
-- editor de modelos de Workbench 8.0 no guarda las restricciones CHECK.
-- Requiere MySQL 8.0.16 o superior.
-- Autor: Diego Alejandro Correa Quiroz - Ficha 3336218
-- =====================================================================
USE `cryptowallet_educativa`;

-- El saldo educativo nunca puede ser negativo
ALTER TABLE usuario
  ADD CONSTRAINT ck_usuario_saldo CHECK (saldo_educativo >= 0);

-- El valor del portafolio no puede ser negativo
ALTER TABLE portafolio
  ADD CONSTRAINT ck_portafolio_valor CHECK (valor_total >= 0);

-- El precio de una criptomoneda no puede ser negativo
ALTER TABLE criptomoneda
  ADD CONSTRAINT ck_criptomoneda_precio CHECK (precio_actual >= 0);

-- La cantidad que se tiene de una criptomoneda no puede ser negativa
ALTER TABLE posicion
  ADD CONSTRAINT ck_posicion_cantidad CHECK (cantidad >= 0);

-- Toda operación debe tener cantidad y precio mayores que cero
ALTER TABLE operacion
  ADD CONSTRAINT ck_operacion_cantidad CHECK (cantidad > 0),
  ADD CONSTRAINT ck_operacion_precio CHECK (precio_unitario > 0);
