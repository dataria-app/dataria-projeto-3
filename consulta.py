"""Roda uma consulta SQL no banco do projeto e mostra o resultado.

Uso:
    python consulta.py "SELECT COUNT(*) FROM dim_fornecedor"
"""

import sys
from pathlib import Path

import duckdb

PASTA = Path(__file__).resolve().parent
BANCO = PASTA / "dados" / "fornecedores_es.duckdb"
PASTA_NO_SQL = PASTA.as_posix().replace("'", "''")  # no SQL, apóstrofo vai dobrado

if len(sys.argv) != 2:
    print('Uso: python consulta.py "SELECT ..."')
    sys.exit(1)

BANCO.parent.mkdir(parents=True, exist_ok=True)
with duckdb.connect(str(BANCO)) as con:
    con.execute(f"SET file_search_path = '{PASTA_NO_SQL}'")
    con.sql(sys.argv[1]).show()
