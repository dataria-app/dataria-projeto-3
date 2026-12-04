-- Missão 4: tipos de verdade, só empresas e nenhum nome ou CNPJ daqui para a frente.
-- Uma linha continua sendo um contrato numa captura.

CREATE OR REPLACE TABLE stg_contratos AS
WITH limpo AS (
    SELECT
        CAST(regexp_extract(filename, '(\d{4}-\d{2}-\d{2})\.csv$', 1) AS DATE) AS captura,
        CAST(IdOrgao AS INTEGER) AS id_orgao,
        TRIM(NumeroDocumento) AS numero_documento,
        CnpjFornecedor AS cnpj,
        TRIM(regexp_replace(regexp_replace(upper(strip_accents(Fornecedor)), '[^A-Z0-9 ]', ' ', 'g'), ' +', ' ', 'g')) AS nome,
        CAST(strptime(DataCelebracao, '___') AS DATE) AS data_celebracao,
        CAST(REPLACE(ValorFinal, '___', '___') AS DECIMAL(15, 2)) AS valor_final
    FROM contratos_bruto
    WHERE length(CnpjFornecedor) = ___
)
SELECT
    captura,
    id_orgao,
    numero_documento,
    'F' || lpad(CAST(DENSE_RANK() OVER (ORDER BY ___) AS VARCHAR), 4, '0') AS fornecedor,
    'N' || lpad(CAST(DENSE_RANK() OVER (ORDER BY ___) AS VARCHAR), 4, '0') AS nome_codigo,
    data_celebracao,
    valor_final
FROM limpo;
