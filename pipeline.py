"""Baixa três capturas dos contratos de 2021 do Espírito Santo, monta o histórico dos fornecedores e faz o gráfico.

Uso (na pasta do projeto):
    python pipeline.py
"""

import hashlib
from pathlib import Path

import duckdb
import matplotlib
import requests

matplotlib.use("Agg")  # salva o PNG sem abrir janela
import matplotlib.pyplot as plt

PASTA = Path(__file__).resolve().parent
PASTA_BRUTO = PASTA / "dados" / "bruto"
BANCO = PASTA / "dados" / "fornecedores_es.duckdb"
PASTA_NO_SQL = PASTA.as_posix().replace("'", "''")  # no SQL, apóstrofo vai dobrado
PASTA_SQL = PASTA / "sql"

# ---- Missão 2: as três capturas ----

# As datas das três capturas, entre aspas e no formato aaaa-mm-dd.
CAPTURAS = [___, ___, ___]

URL_OFICIAL = (
    "https://dados.es.gov.br/dataset/36f4bfc0-48f2-4cf9-a812-5249724da742"
    "/resource/01eab5a5-9c8f-4dd4-bf31-dcdbae5f2b5a/download/contratos-2021.csv"
)

# Na terceira captura, o portal mandou o download para o armazenamento de arquivos do governo do ES,
# e o Internet Archive guardou esse segundo endereço.
URL_ARMAZENAMENTO = (
    "https://one.s3.es.gov.br/pr-ckan-store/resources/01eab5a5-9c8f-4dd4-bf31-dcdbae5f2b5a"
    "/contratos-2021.csv"
)
# A consulta depois do `?` é a de um link de download temporário que o próprio portal entrega a
# qualquer pessoa que baixa o arquivo. Ela traz o identificador público da chave de acesso do
# armazenamento do Estado (não a chave secreta) e uma assinatura que valia só para este arquivo,
# por 1 hora, e expirou em 04/12/2026 às 20:30 (UTC). Ela não dá acesso a nada; serve só para o
# Internet Archive achar a cópia.
CONSULTA_ARMAZENAMENTO = (
    "?response-content-disposition=attachment%3B%20filename%3Dcontratos-2021.csv"
    "&X-Amz-Algorithm=AWS4-HMAC-SHA256"
    "&X-Amz-Credential=UxRlaz43UkOHSSkK3127%2F20261204%2Fus-east-1%2Fs3%2Faws4_request"
    "&X-Amz-Date=20261204T193038Z&X-Amz-Expires=3600&X-Amz-SignedHeaders=host"
    "&X-Amz-Signature=db2dcdcbad798daa69ebee74d1301a70066cbfdae8d4630da0a737ac1167c7a8"
)

# De onde vem cada captura. O arquivo oficial é reescrito todo dia, então cada captura vem de uma
# cópia que não muda, guardada no Internet Archive.
COPIAS = {
    "contratos-2021-2022-07-12.csv": f"https://web.archive.org/web/20220712060822id_/{URL_OFICIAL}",
    "contratos-2021-2025-04-21.csv": f"https://web.archive.org/web/20250421095543id_/{URL_OFICIAL}",
    "contratos-2021-2026-12-04.csv": (
        f"https://web.archive.org/web/20261204193040id_/{URL_ARMAZENAMENTO}{CONSULTA_ARMAZENAMENTO}"
    ),
}

# O sha256 de cada arquivo: se um byte muda, ele muda. Não bate quando o download parou no meio
# ou o arquivo é outro.
SHA256 = {
    "contratos-2021-2022-07-12.csv": "0e0db189aa31c6da280f9c3378e05272f9d978e98a2ddd10ab2494fe1dbd0f08",
    "contratos-2021-2025-04-21.csv": "43e25ea1ee5e02f6b65ba2a34db1ba25b9d18c1f18daf37bbd2ad96bf9950b4d",
    "contratos-2021-2026-12-04.csv": "b7077ff7f13429ec37b2e0d8d7b5f2cce64b674e47e7287a55b570eba2e4cace",
}


def conferir_arquivo(nome: str, conteudo: bytes) -> None:
    if hashlib.sha256(conteudo).hexdigest() != SHA256[nome]:
        raise SystemExit(f"{nome} não é o arquivo do projeto. Apague e baixe de novo.")


# O maior dos três arquivos tem menos de 3 MB. Um download que passa do limite não é o arquivo:
# ele para ali, antes de encher a memória ou o disco.
LIMITE_BYTES = 10 * 1024 * 1024


def baixar_arquivo(nome: str) -> bytes:
    partes = []
    recebido = 0
    with requests.get(COPIAS[nome], timeout=120, stream=True) as resposta:
        resposta.raise_for_status()
        for parte in resposta.iter_content(chunk_size=1024 * 1024):
            recebido += len(parte)
            if recebido > LIMITE_BYTES:
                raise SystemExit(
                    f"{nome} passou de 10 MB e não é o arquivo do projeto. "
                    "Apague o que sobrou em dados/bruto e rode de novo mais tarde."
                )
            partes.append(parte)
    return b"".join(partes)


def baixar() -> None:
    PASTA_BRUTO.mkdir(parents=True, exist_ok=True)
    for captura in CAPTURAS:
        nome = f"contratos-2021-{captura}.csv"
        destino = PASTA_BRUTO / nome
        if nome not in SHA256:
            raise SystemExit(f"{nome} não é um arquivo do projeto. Confira as datas em CAPTURAS.")
        if destino.exists():
            conferir_arquivo(nome, destino.read_bytes())
        else:
            conteudo = baixar_arquivo(nome)
            conferir_arquivo(nome, conteudo)
            destino.write_bytes(conteudo)
        print(f"{nome}: pronto em dados/bruto")


# ---- Missões 3 a 7: os arquivos .sql, na ordem ----

ARQUIVOS_SQL = [
    # Em cada missão, apague o "# " do começo da linha dela.
    # "01_staging.sql",  # missão 3
    # "02_limpar.sql",  # missão 4
    # "03_retrato.sql",  # missão 5
    # "04_historico.sql",  # missão 6
    # "05_fato.sql",  # missão 7
]


def rodar_sql(con, arquivo: str) -> None:
    sql = (PASTA_SQL / arquivo).read_text(encoding="utf-8")
    con.execute(sql)
    print(f"ok: {arquivo}")


# ---- Missão 8: o gráfico ----

FAZER_GRAFICO = False  # na missão 8, troque por True


def grafico(con) -> None:
    sql = (PASTA_SQL / "06_grafico.sql").read_text(encoding="utf-8")
    linhas = con.execute(sql).fetchall()
    capturas = [str(linha[___]) for linha in linhas]
    valores = [float(linha[___]) for linha in linhas]

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(capturas, valores)
    ax.set_title("___")
    ax.set_ylabel("R$ milhões")
    fig.text(0.01, 0.01, "Fonte: Governo do Espírito Santo, Contratos 2021, CC BY.", fontsize=8)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(PASTA / "grafico.png", dpi=150)
    print(f"gráfico: {len(linhas)} barras")


def main() -> None:
    baixar()
    if not ARQUIVOS_SQL:
        return
    with duckdb.connect(str(BANCO)) as con:
        con.execute(f"SET file_search_path = '{PASTA_NO_SQL}'")
        for arquivo in ARQUIVOS_SQL:
            rodar_sql(con, arquivo)
        if FAZER_GRAFICO:
            grafico(con)


if __name__ == "__main__":
    main()
