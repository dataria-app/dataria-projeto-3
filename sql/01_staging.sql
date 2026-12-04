-- Missão 3: carrega as três capturas do jeito que vieram, tudo como texto.
-- A captura de 2022 tem 24 colunas e as outras, 26: union_by_name junta as colunas pelo nome.
-- filename guarda de qual arquivo veio a linha.

CREATE OR REPLACE TABLE contratos_bruto AS
SELECT *
FROM read_csv(
    'dados/bruto/___',
    delim = '___',
    header = true,
    all_varchar = true,
    filename = true,
    union_by_name = ___
);
