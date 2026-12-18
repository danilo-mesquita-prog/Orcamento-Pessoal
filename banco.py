"""Criação e conexão com o banco de dados SQLite."""

import sqlite3  # Biblioteca padrão para trabalhar com SQLite.
from contextlib import contextmanager  # Cria gerenciador de contexto que também fecha a conexão.
from pathlib import Path  # Manipula caminhos de arquivos.


CAMINHO_BANCO = Path(__file__).resolve().parent / "orcamento.db"  # Define o banco ao lado do projeto.


def conectar(caminho=None):  # Abre uma conexão com o banco de dados.
    arquivo = Path(caminho) if caminho else CAMINHO_BANCO  # Permite usar banco alternativo nos testes.
    arquivo.parent.mkdir(parents=True, exist_ok=True)  # Garante que a pasta do banco exista.
    conexao = sqlite3.connect(arquivo)  # Abre ou cria o arquivo SQLite.
    conexao.row_factory = sqlite3.Row  # Permite acessar colunas pelo nome.
    conexao.execute("PRAGMA foreign_keys = ON")  # Ativa a validação das chaves estrangeiras.
    return conexao  # Entrega a conexão ao restante do sistema.


@contextmanager
def transacao(caminho=None):  # Abre conexão, confirma (commit) ao sair e SEMPRE fecha.
    conexao = conectar(caminho)  # Abre a conexão.
    try:  # Garante o fechamento mesmo com erro.
        with conexao:  # Commit se tudo der certo, rollback se houver exceção.
            yield conexao  # Entrega a conexão ao chamador.
    finally:  # Executa sempre.
        conexao.close()  # O "with sqlite3" sozinho NÃO fecha a conexão (corrige vazamento).


def inicializar_banco(caminho=None):  # Cria as tabelas necessárias caso não existam.
    with transacao(caminho) as conexao:  # Abre conexão e confirma transação automaticamente.
        conexao.execute("""CREATE TABLE IF NOT EXISTS categorias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL COLLATE NOCASE UNIQUE,
            tipo TEXT NOT NULL CHECK(tipo IN ('receita', 'despesa'))
        )""")  # Cria tabela de categorias com nomes sem repetição.
        conexao.execute("""CREATE TABLE IF NOT EXISTS lancamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            descricao TEXT NOT NULL,
            valor_centavos INTEGER NOT NULL CHECK(valor_centavos > 0),
            data TEXT NOT NULL,
            tipo TEXT NOT NULL CHECK(tipo IN ('receita', 'despesa')),
            categoria_id INTEGER NOT NULL,
            FOREIGN KEY(categoria_id) REFERENCES categorias(id)
        )""")  # Cria tabela de lançamentos vinculada às categorias.
