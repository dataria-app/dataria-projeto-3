# O histórico dos fornecedores do Espírito Santo

![Estrutura](../../actions/workflows/conferir.yml/badge.svg)

Modelo do Projeto 3 da [Dataria](https://github.com/dataria-app). Você completa um pipeline em Python e DuckDB que carrega três capturas do mesmo arquivo de contratos de 2021 do Governo do Espírito Santo, troca nomes e CNPJs por códigos e monta uma dimensão de fornecedores com histórico (SCD tipo 2). A pergunta: quantos fornecedores mudaram de nome de uma captura para outra?

O passo a passo fica no app. Aqui está a pasta pronta, com lacunas marcadas com `___`.

## Comece

**Com o Git.** Em **Use this template**, escolha **Create a new repository** e clone o seu repositório.

**Sem o Git.** Em **Code**, escolha **Download ZIP**, extraia e entre na pasta que tem o `requirements.txt`. O Git só faz falta no fim, para publicar.

Na pasta, com o Python 3.11 ou mais novo, crie e ative a venv.

Windows (PowerShell):

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS e Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Com `(.venv)` no começo da linha, instale as bibliotecas:

```bash
python -m pip install -r requirements.txt -c constraints.txt
```

## Confira

```bash
python dataria.py conferir 1
```

O conferidor olha se os arquivos, as tabelas e as colunas existem e mostra um código com os valores que as suas consultas devolveram. Cole o código na missão, no app. O conferidor não sabe as respostas, não acessa a internet e não envia nada; ele roda as suas consultas.

## A pasta

| Arquivo       | O que é                                                                      |
| ------------- | ---------------------------------------------------------------------------- |
| `pipeline.py` | baixa as capturas, monta o modelo e desenha o gráfico                        |
| `sql/`        | o bruto, a limpeza, o retrato, o histórico, a fato, o gráfico e as perguntas |
| `consulta.py` | roda uma consulta no banco                                                   |
| `dataria.py`  | o conferidor; `dataria.json` diz o que ele olha                              |
| `dados/`      | criada quando você roda; não vai para o GitHub                               |

O selo no topo confere só a estrutura: os arquivos no lugar e nenhum dado no Git. Ele não confere respostas.

No fim, troque este README pelo do kit do projeto.

## Dados e licença

Os dados não estão aqui. São três cópias, de datas diferentes, do arquivo de contratos de 2021 do [Portal de Dados Abertos do Espírito Santo](https://dados.es.gov.br/dataset/portal-da-transparencia-contratos). O catálogo do portal indica Creative Commons Atribuição (CC BY), sem número de versão (consulta em 04/12/2026). As três cópias vêm do Internet Archive. Se você publicar resultados, cite a fonte e diga o que mudou.

O arquivo traz o nome e o CNPJ de cada fornecedor. O pipeline troca os dois por códigos logo depois de carregar, e a pasta `dados/` fica fora do Git. Não publique nomes nem CNPJs no seu README.

Não publique nem compartilhe os arquivos de `dados/bruto` nem o `dados/fornecedores_es.duckdb`, nem prints da tabela `contratos_bruto`: eles têm CPF e nome de pessoas. Para mostrar o projeto, use os códigos, o gráfico e os números das perguntas.

O código do modelo é MIT (`LICENSE`). Na parte que você escrever, o copyright é seu: acrescente uma linha com o seu nome no `LICENSE`, se quiser, e mantenha a que já está lá.

Projeto independente, sem vínculo com o Governo do Espírito Santo, o Internet Archive ou o GitHub.
