-- Missão 5: um retrato por captura, com uma linha por fornecedor.
-- Quando o mesmo fornecedor aparece com nomes diferentes na mesma captura, vale o nome do contrato
-- mais recente; no empate, o menor código de nome.

CREATE OR REPLACE TABLE fornecedor_captura AS
WITH ordenado AS (
    SELECT
        captura,
        fornecedor,
        nome_codigo,
        ROW_NUMBER() OVER (
            PARTITION BY ___
            ORDER BY ___
        ) AS ordem
    FROM stg_contratos
)
SELECT captura, fornecedor, nome_codigo
FROM ordenado
WHERE ordem = ___;
