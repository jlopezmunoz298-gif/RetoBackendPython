-- ============================================================
-- Parte 2 - Consulta SQL
-- Base de datos: Fondos
-- ============================================================
-- Consulta: Obtener los nombres de los clientes que tienen inscrito
-- algún producto disponible SOLO en las sucursales que visitan.
--
-- Interpretación: un producto esta disponible "solo en las sucursales que visita"
-- si TODAS las sucursales donde ese producto esta disponible son sucursales
-- que el cliente visita. Es decir, no existe ninguna sucursal que ofrezca
-- el producto donde el cliente NO haya ido.
-- ============================================================

SELECT DISTINCT c.nombre
FROM Cliente c
INNER JOIN Inscripcion i ON i.idCliente = c.id
WHERE NOT EXISTS (
    -- Buscar alguna sucursal que ofrezca el producto inscrito
    -- y que el cliente NO visite
    SELECT 1
    FROM Disponibilidad d
    WHERE d.idProducto = i.idProducto
      AND d.idSucursal NOT IN (
          SELECT v.idSucursal
          FROM Visitan v
          WHERE v.idCliente = c.id
      )
);
