-- Missão 7: um contrato por captura, ligado à versão do fornecedor que valia naquela captura.

CREATE OR REPLACE TABLE fato_contrato AS
SELECT
    c.captura,
    c.id_orgao,
    c.numero_documento,
    d.sk_fornecedor,
    c.data_celebracao,
    c.valor_final
FROM stg_contratos AS c
JOIN dim_fornecedor AS d
    ON d.fornecedor = c.fornecedor
    AND d.valido_de ___ c.captura
    AND (d.valido_ate ___ c.captura OR ___);
