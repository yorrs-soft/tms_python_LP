-- El dump deja estado_programacion sin llave al catálogo.
-- Los viajes de semilla usan 1 y 2, que sí existen en catalogo_estados_programacion.
ALTER TABLE programacion_unidades
  ADD CONSTRAINT fk_estado_programacion
  FOREIGN KEY (estado_programacion)
  REFERENCES catalogo_estados_programacion (id_estados);
