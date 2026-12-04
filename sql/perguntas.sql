-- Missões 6 a 8: as perguntas do projeto. Deixe as linhas -- P1. a -- P6. como estão:
-- o conferidor acha cada consulta por elas. O número da resposta vai na primeira coluna.

-- P1. Quantos fornecedores têm mais de uma versão na dimensão?
SELECT COUNT(*) AS fornecedores
FROM (
    SELECT fornecedor
    FROM dim_fornecedor
    GROUP BY ___
    HAVING ___
) AS t;

-- P2. Quantas versões da dimensão valiam em 21/04/2025?
SELECT COUNT(*) AS versoes
FROM dim_fornecedor
WHERE ___
    AND (___);

-- P3. Na captura de 21/04/2025, quantos contratos estão ligados a uma versão que não é mais a atual?
SELECT COUNT(*) AS contratos
FROM fato_contrato AS f
JOIN dim_fornecedor AS d ON ___
WHERE f.captura = DATE '2025-04-21'
    AND ___;

-- P4. Quantos contratos da captura de 21/04/2025 não estavam na de 12/07/2022?
-- Um contrato é o órgão mais o número do documento.
SELECT COUNT(*) AS contratos
FROM (
    SELECT ___ FROM stg_contratos WHERE captura = DATE '2025-04-21'
    ___
    SELECT ___ FROM stg_contratos WHERE captura = DATE '2022-07-12'
) AS t;

-- P5. Quanto o valor final somado mudou de 12/07/2022 para 04/12/2026, em reais, sem centavos?
-- A última captura menos a primeira.

-- P6. Quanto valem, em reais e sem centavos, os contratos de 04/12/2026 que não estavam em 12/07/2022?
-- Parta da última captura e fique com os contratos sem par na primeira.
