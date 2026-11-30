"""Persistência e regras de negócio do cadastro de clientes."""
from contextlib import closing
from dataclasses import dataclass
import sqlite3


@dataclass(frozen=True)
class Cliente:
    """Registro imutável com identificador, nome e e-mail."""
    id: int
    nome: str
    email: str


class Repositorio:
    """Gerencia clientes em um arquivo SQLite local."""

    def __init__(self, caminho):
        """Inicializa o banco e cria a tabela caso ainda não exista."""
        self.caminho = caminho
        with closing(sqlite3.connect(self.caminho)) as conexao, conexao:
            conexao.execute('CREATE TABLE IF NOT EXISTS clientes (id INTEGER PRIMARY KEY, nome TEXT NOT NULL, email TEXT NOT NULL UNIQUE)')

    def criar(self, nome, email):
        """Insere um cliente e devolve o registro persistido."""
        with closing(sqlite3.connect(self.caminho)) as conexao, conexao:
            cursor = conexao.execute('INSERT INTO clientes (nome, email) VALUES (?, ?)', (nome, email))
            return Cliente(cursor.lastrowid, nome, email)

    def listar(self):
        """Retorna todos os clientes em ordem crescente de identificador."""
        with closing(sqlite3.connect(self.caminho)) as conexao:
            return [Cliente(*linha) for linha in conexao.execute('SELECT id, nome, email FROM clientes ORDER BY id')]
