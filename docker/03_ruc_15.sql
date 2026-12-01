-- clientes.ruc es varchar(15). programacion y facturas quedaron en 11
-- y rechazaban un RUC del mismo tamaño que el catálogo de clientes.
ALTER TABLE facturas DROP FOREIGN KEY fk_facturas_ruc;
ALTER TABLE facturas
  MODIFY ruc varchar(15) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL;
ALTER TABLE facturas
  ADD CONSTRAINT fk_facturas_ruc FOREIGN KEY (ruc) REFERENCES clientes (ruc);

ALTER TABLE programacion_unidades DROP FOREIGN KEY fk_ruc;
ALTER TABLE programacion_unidades
  MODIFY ruc varchar(15) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL;
ALTER TABLE programacion_unidades
  ADD CONSTRAINT fk_ruc FOREIGN KEY (ruc) REFERENCES clientes (ruc) ON UPDATE CASCADE;
