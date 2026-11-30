"""Persistência e regras de negócio do cadastro de clientes."""
from contextlib import closing
from dataclasses import dataclass
import sqlite3
import re


def validar(nome, email):
    """Normaliza nome e e-mail; rejeita campos vazios ou e-mail inválido."""
    nome, email = nome.strip(), email.strip().lower()
    if not nome or len(nome) > 120:
        raise ValueError('Informe um nome de até 120 caracteres.')
    if len(email) > 254 or not re.fullmatch(r'[^@\s]+@[^@\s.]+(?:\.[^@\s.]+)+', email):
        raise ValueError('Informe um e-mail válido.')
    return nome, email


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
        with self._conectar() as conexao, conexao:
            conexao.execute('CREATE TABLE IF NOT EXISTS clientes (id INTEGER PRIMARY KEY, nome TEXT NOT NULL, email TEXT NOT NULL UNIQUE)')

    def _conectar(self):
        return closing(sqlite3.connect(self.caminho))

    def criar(self, nome, email):
        """Insere um cliente e devolve o registro persistido."""
        nome, email = validar(nome, email)
        try:
            with self._conectar() as conexao, conexao:
                cursor = conexao.execute('INSERT INTO clientes (nome, email) VALUES (?, ?)', (nome, email))
                return Cliente(cursor.lastrowid, nome, email)
        except sqlite3.IntegrityError as erro:
            raise ValueError('E-mail já cadastrado.') from erro

    def listar(self):
        """Retorna todos os clientes em ordem crescente de identificador."""
        with self._conectar() as conexao:
            return [self._registro(linha) for linha in conexao.execute('SELECT id, nome, email FROM clientes ORDER BY id')]

    @staticmethod
    def _registro(linha):
        return Cliente(*linha) if linha else None

    def buscar(self, identificador):
        """Retorna um cliente pelo ID ou None quando não encontrado."""
        with self._conectar() as conexao:
            linha = conexao.execute('SELECT id, nome, email FROM clientes WHERE id = ?', (identificador,)).fetchone()
            return self._registro(linha)

    def atualizar(self, identificador, nome, email):
        """Atualiza nome e e-mail; retorna None se o ID não existir."""
        nome, email = validar(nome, email)
        try:
            with self._conectar() as conexao, conexao:
                cursor = conexao.execute('UPDATE clientes SET nome = ?, email = ? WHERE id = ?', (nome, email, identificador))
                return Cliente(identificador, nome, email) if cursor.rowcount else None
        except sqlite3.IntegrityError as erro:
            raise ValueError('E-mail já cadastrado.') from erro

    def excluir(self, identificador):
        """Remove um cliente e indica se um registro foi excluído."""
        with self._conectar() as conexao, conexao:
            return conexao.execute('DELETE FROM clientes WHERE id = ?', (identificador,)).rowcount > 0
