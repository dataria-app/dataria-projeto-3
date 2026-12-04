"""Conferidor do projeto.

Uso, na pasta do projeto:
    python dataria.py conferir       roda todas as missões, até a primeira que falta
    python dataria.py conferir 5     roda só a missão 5
    python dataria.py estrutura      confere os arquivos, sem dados e sem internet

Ele olha só a forma: se os arquivos, as tabelas e as colunas existem e se as consultas devolvem
linhas. Não sabe nenhuma resposta. O código que ele mostra leva os valores que as suas consultas
devolveram, à vista, mais 4 caracteres que acham erro de digitação. Quem confere é o app.

O conferidor não acessa a internet, não pede login e não envia nada; ele roda as suas consultas.
"""

from __future__ import annotations

import importlib.util
import json
import math
import re
import subprocess
import sys
import zlib
from decimal import Decimal
from pathlib import Path

PASTA = Path(__file__).resolve().parent
PYTHON_MINIMO = (3, 11)
LACUNA = re.compile(r"(?<!\w)___(?!\w)")
# Como o app lê um valor: um número sem expoente e sem separador de milhar.
VALOR = re.compile(r"-?[0-9]{1,12}([.,][0-9]{1,9})?")
# Sem I, L, O e U, que se confundem com 1, 0 e V.
ALFABETO = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"


def mostrar(texto: str = "") -> None:
    """Imprime uma linha. Caractere de controle vira "?": nomes e erros vêm de fora."""
    print("".join(c if c.isprintable() else "?" for c in texto))


class Parou(Exception):
    """Algo falta na missão. A mensagem diz o que aconteceu e como resolver."""


# ---- Código ----


def verificador(corpo: str) -> str:
    """Os 20 bits baixos do CRC, em 4 caracteres. Acha erro de digitação; não é segredo."""
    crc = zlib.crc32(corpo.encode("ascii"))
    return "".join(ALFABETO[(crc >> bits) & 31] for bits in (15, 10, 5, 0))


def montar_codigo(projeto: int, missao: int, valores: list[str]) -> str:
    for valor in valores:
        if not VALOR.fullmatch(valor):
            raise ValueError(f"valor fora do formato: {valor!r}")
    corpo = "/".join(["D1", f"P{projeto}", f"M{missao}", *valores])
    return f"{corpo}/{verificador(corpo)}"


def como_texto(valor, onde: str) -> str:
    """O valor de uma célula como vai no código."""
    if valor is None:
        raise Parou(f"{onde} devolveu NULL. Confira os filtros e as colunas da consulta.")
    texto = ""
    if isinstance(valor, str):
        texto = valor.strip()
    elif isinstance(valor, (int, float, Decimal)) and not isinstance(valor, bool):
        if math.isfinite(valor):
            numero = Decimal(str(valor))
            if numero.as_tuple().exponent < -6:
                numero = round(numero, 6)
            texto = format(numero, "f")
    if not VALOR.fullmatch(texto):
        raise Parou(
            f"{onde} devolveu {str(valor)[:40]!r}, e aqui vai um número. "
            "Confira qual é a primeira coluna do SELECT."
        )
    return texto


# ---- Arquivos ----


def ler(caminho: str) -> str:
    try:
        return (PASTA / caminho).read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        raise Parou(
            f"Não achei {caminho}. Confira o nome do arquivo e se você está na pasta do projeto."
        ) from None
    except UnicodeDecodeError:
        raise Parou(f"{caminho} não está em UTF-8. Salve de novo no editor como UTF-8.") from None
    except OSError as erro:
        raise Parou(f"Não deu para ler {caminho}: {erro.strerror}. Confira as permissões.") from None


def sem_comentarios(texto: str, marca: str) -> str:
    return "\n".join(linha.split(marca)[0] for linha in texto.splitlines())


def lacunas(caminho: str) -> list[int]:
    """As linhas de código que ainda têm ___. Linha comentada não conta."""
    marca = "--" if caminho.endswith(".sql") else "#"
    linhas = sem_comentarios(ler(caminho), marca).splitlines()
    return [n for n, linha in enumerate(linhas, 1) if LACUNA.search(linha)]


def consulta_da_pergunta(nome: str) -> str:
    """A consulta depois do comentário "-- P1." em sql/perguntas.sql."""
    partes = re.split(r"(?m)^--[ \t]*(P[0-9]+)\b", ler("sql/perguntas.sql"))
    achadas = {partes[i]: partes[i + 1] for i in range(1, len(partes) - 1, 2)}
    if nome not in achadas:
        raise Parou(
            f"Não achei a {nome} em sql/perguntas.sql. "
            f"A linha antes da consulta precisa começar com -- {nome}."
        )
    # O que sobra da linha "-- P1." é o texto da pergunta, não SQL.
    sql = sem_comentarios(achadas[nome].partition("\n")[2], "--").strip()
    if not sql:
        raise Parou(f"A {nome} ainda não tem consulta em sql/perguntas.sql. Escreva e salve.")
    if LACUNA.search(sql):
        raise Parou(f"A {nome} ainda tem ___ em sql/perguntas.sql. Complete as lacunas e salve.")
    return sql


# ---- Banco ----


def conectar(projeto: dict):
    try:
        import duckdb
    except ImportError as erro:
        raise Parou(
            "Não deu para usar o duckdb neste Python. Ative a venv e rode "
            f"python -m pip install -r requirements.txt. O Python disse: {linha(erro)}"
        ) from None

    if "," in PASTA.as_posix():
        raise Parou(
            f"O caminho desta pasta tem vírgula ({PASTA}), e o DuckDB lê a vírgula como separador "
            "de pastas. Mova ou renomeie a pasta, sem vírgula, e rode de novo."
        )
    banco = PASTA / projeto["banco"]
    try:
        # Só leitura: conferir nunca muda o seu banco.
        con = duckdb.connect(str(banco), read_only=True) if banco.exists() else duckdb.connect()
    except duckdb.Error as erro:
        raise Parou(
            f"Não deu para abrir {projeto['banco']}. Feche o outro programa que está usando "
            f"o banco, ou apague o arquivo e rode python pipeline.py. O DuckDB disse: {linha(erro)}"
        ) from None
    # Nenhuma extensão é baixada nem carregada sozinha, e a consulta não muda isso.
    con.execute("SET autoinstall_known_extensions = false")
    con.execute("SET autoload_known_extensions = false")
    pasta_no_sql = PASTA.as_posix().replace("'", "''")
    con.execute(f"SET file_search_path = '{pasta_no_sql}'")
    con.execute("SET lock_configuration = true")
    return con


def linha(erro: Exception) -> str:
    return (str(erro).strip().splitlines() or [type(erro).__name__])[0]


def rodar(con, sql: str, onde: str):
    import duckdb

    try:
        cursor = con.execute(sql)
        return [coluna[0] for coluna in cursor.description or []], cursor.fetchall()
    except duckdb.Error as erro:
        raise Parou(f"{onde} deu erro no DuckDB: {linha(erro)}") from None


def conferir_tabela(con, tabela: str, colunas: dict[str, str]) -> str:
    _, achadas = rodar(
        con,
        "SELECT column_name, data_type FROM information_schema.columns "
        f"WHERE table_name = '{tabela}'",
        f"A leitura da tabela {tabela}",
    )
    if not achadas:
        raise Parou(
            f"A tabela {tabela} não existe no banco. Confira o arquivo .sql e rode python pipeline.py."
        )
    tipos = dict(achadas)
    for coluna, tipo in colunas.items():
        if coluna not in tipos:
            raise Parou(
                f"A tabela {tabela} não tem a coluna {coluna}. "
                f"Ela tem: {', '.join(tipos)}. Confira o nome depois do AS."
            )
        if not tipos[coluna].startswith(tipo):
            raise Parou(
                f"A coluna {coluna} da tabela {tabela} é {tipos[coluna]}, e aqui é {tipo}. "
                "Confira o CAST no arquivo .sql e rode python pipeline.py."
            )
    _, linhas = rodar(con, f"SELECT COUNT(*) FROM {tabela}", f"A tabela {tabela}")
    if linhas[0][0] == 0:
        raise Parou(
            f"A tabela {tabela} está vazia. Confira a janela de datas e rode python pipeline.py."
        )
    return f"tabela {tabela}, com {', '.join(colunas)}"


def valor_de(con, item: dict) -> str:
    """O valor de um checkpoint: a primeira coluna da primeira linha, ou o número da faixa."""
    if "pergunta" in item:
        onde, sql = f"A {item['pergunta']}", consulta_da_pergunta(item["pergunta"])
    else:
        onde, sql = "A consulta da missão", item["consulta"]
    _, linhas = rodar(con, sql, onde)
    if "faixa" in item:
        linhas = [uma[1:] for uma in linhas if len(uma) > 1 and uma[0] == item["faixa"]]
        if not linhas:
            raise Parou(
                f"{onde} não devolveu a faixa {item['faixa']}. "
                "A primeira coluna é a faixa e a segunda é a contagem."
            )
    if not linhas:
        raise Parou(f"{onde} não devolveu nenhuma linha. Confira os filtros e os dados baixados.")
    return como_texto(linhas[0][0], onde)


# ---- Missões ----


def conferir_missao(projeto: dict, missao: dict) -> None:
    mostrar()
    mostrar(f"Missão {missao['ordem']}: {missao['titulo']}")

    def ok(texto: str) -> None:
        mostrar(f"  [ok] {texto}")

    for biblioteca in missao.get("bibliotecas", []):
        if importlib.util.find_spec(biblioteca) is None:
            raise Parou(
                f"A biblioteca {biblioteca} não está instalada neste Python. Ative a venv e rode "
                "python -m pip install -r requirements.txt."
            )
        ok(f"biblioteca {biblioteca}")
    for caminho in missao.get("sem_lacunas", []):
        linhas = lacunas(caminho)
        if linhas:
            raise Parou(
                f"{caminho} ainda tem ___ na linha {linhas[0]}. Complete as lacunas e salve."
            )
        ok(f"{caminho} sem lacunas")
    for caminho in missao.get("arquivos", []):
        arquivo = PASTA / caminho
        try:
            vazio = arquivo.stat().st_size == 0
        except FileNotFoundError:
            vazio = True
        except OSError as erro:
            raise Parou(
                f"Não deu para ler {caminho}: {erro.strerror}. Confira as permissões."
            ) from None
        if vazio:
            abertas = lacunas("pipeline.py")
            if abertas:
                raise Parou(
                    f"Não achei {caminho}, e pipeline.py ainda tem ___ na linha {abertas[0]}. "
                    "Complete, salve e rode python pipeline.py."
                )
            raise Parou(f"Não achei {caminho}, ou ele está vazio. Rode python pipeline.py.")
        ok(caminho)

    con = conectar(projeto)
    try:
        for tabela, colunas in missao.get("tabelas", {}).items():
            ok(conferir_tabela(con, tabela, colunas))
        if "grafico" in missao:
            arquivo = missao["grafico"]["arquivo"]
            sql = sem_comentarios(ler(arquivo), "--").strip()
            if not sql:
                raise Parou(f"{arquivo} ainda não tem consulta. Escreva e salve.")
            colunas, linhas = rodar(con, sql, arquivo)
            if colunas != missao["grafico"]["colunas"]:
                raise Parou(
                    f"{arquivo} devolve as colunas {', '.join(colunas)}. "
                    f"Aqui são {', '.join(missao['grafico']['colunas'])}, nessa ordem."
                )
            if not linhas:
                raise Parou(f"{arquivo} não devolveu nenhuma linha. Confira o JOIN.")
            ok(arquivo)
        valores = []
        for item in missao["valores"]:
            valores.append(valor_de(con, item))
            ok(f"{item.get('pergunta', 'consulta da missão')} devolveu {valores[-1]}")
    finally:
        con.close()

    mostrar(f"  Código da missão {missao['ordem']}:")
    mostrar(montar_codigo(projeto["projeto"], missao["ordem"], valores))
    mostrar("  Cole no app. É ele que diz se os valores estão certos.")


def conferir(projeto: dict, pedida: str | None) -> int:
    missoes = projeto["missoes"]
    if pedida is not None:
        escolhidas = [m for m in missoes if str(m["ordem"]) == pedida]
        if not escolhidas:
            mostrar(f"Não existe a missão {pedida}. Use um número de 1 a {len(missoes)}.")
            return 2
        missoes = escolhidas
    for missao in missoes:
        try:
            conferir_missao(projeto, missao)
        except Parou as parou:
            mostrar(f"  [falta] {parou}")
            return 1
    return 0


def estrutura(projeto: dict) -> int:
    """Sem dados e sem internet: os arquivos estão no lugar, o Python compila e nada vazou."""
    falhas = 0
    for caminho in projeto["arquivos"]:
        try:
            texto = ler(caminho)
            if caminho.endswith(".py"):
                compile(texto, caminho, "exec")
            abertas = lacunas(caminho) if caminho.endswith((".py", ".sql")) else []
            mostrar(f"[ok] {caminho}" + (f" (lacunas: {len(abertas)})" if abertas else ""))
        except Parou as parou:
            falhas += 1
            mostrar(f"[falta] {parou}")
        except SyntaxError as erro:
            falhas += 1
            mostrar(f"[falta] {caminho} tem um erro de sintaxe na linha {erro.lineno}: {erro.msg}.")
        except (ValueError, RecursionError) as erro:
            falhas += 1
            mostrar(f"[falta] O Python não conseguiu ler {caminho}: {linha(erro)}.")
    try:
        saida = subprocess.run(
            ["git", "ls-files", "-z", "--", "dados", "*.duckdb"],
            cwd=PASTA,
            capture_output=True,
            check=True,
        )
        for nome in filter(None, saida.stdout.decode("utf-8", "replace").split("\0")):
            falhas += 1
            mostrar(
                f"[falta] {nome} está no Git, e os dados ficam fora dele. "
                f'Rode git rm --cached "{nome}" e faça um commit.'
            )
    except (OSError, subprocess.CalledProcessError):
        mostrar("[ok] sem Git nesta pasta: não dá para ver o que está versionado")
    mostrar()
    mostrar(f"{falhas} problema(s) de estrutura. Isto não confere respostas.")
    return 1 if falhas else 0


def main(argumentos: list[str]) -> int:
    for saida in (sys.stdout, sys.stderr):
        if hasattr(saida, "reconfigure"):
            # Um terminal antigo sem acento mostra "?" em vez de parar.
            saida.reconfigure(errors="replace")
    if sys.version_info < PYTHON_MINIMO:
        mostrar("Este projeto precisa do Python 3.11 ou mais novo. Instale e recrie a venv.")
        return 2
    try:
        projeto = json.loads(ler("dataria.json"))
    except Parou as parou:
        mostrar(str(parou))
        return 2
    except (ValueError, RecursionError):
        mostrar("dataria.json mudou e não dá para ler. Copie o do modelo de novo.")
        return 2
    if argumentos[:1] == ["conferir"] and len(argumentos) <= 2:
        return conferir(projeto, argumentos[1] if len(argumentos) == 2 else None)
    if argumentos == ["estrutura"]:
        return estrutura(projeto)
    mostrar("Uso: python dataria.py conferir [missão]")
    mostrar("     python dataria.py estrutura")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
