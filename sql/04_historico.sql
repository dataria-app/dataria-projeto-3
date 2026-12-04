-- Missão 6: a dimensão com histórico (SCD tipo 2). Uma versão nova só quando o nome muda.
-- valido_ate é o valido_de da versão seguinte; a versão atual fica com valido_ate NULL.

CREATE OR REPLACE TABLE dim_fornecedor AS
WITH comparado AS (
    SELECT
        captura,
        fornecedor,
        nome_codigo,
        LAG(___) OVER (PARTITION BY fornecedor ORDER BY captura) AS nome_anterior
    FROM fornecedor_captura
),
versoes AS (
    SELECT fornecedor, nome_codigo, captura AS valido_de
    FROM comparado
    WHERE nome_anterior ___ nome_codigo
)
SELECT
    ROW_NUMBER() OVER (ORDER BY fornecedor, valido_de) AS sk_fornecedor,
    fornecedor,
    nome_codigo,
    valido_de,
    LEAD(valido_de) OVER (PARTITION BY ___ ORDER BY valido_de) AS valido_ate,
    LEAD(valido_de) OVER (PARTITION BY fornecedor ORDER BY valido_de) IS NULL AS atual
FROM versoes;
