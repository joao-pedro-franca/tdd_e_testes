"""Testes de unidade e integração com SQLite temporário."""
import pytest
from cadastro import clientes


@pytest.fixture
def repo(tmp_path):
    return clientes.Repositorio(tmp_path / 'teste.sqlite3')


def test_criar_cliente(repo):
    cliente = repo.criar('Ana Silva', 'ana@example.com')
    assert cliente.id > 0
    assert cliente.nome == 'Ana Silva'
    assert cliente.email == 'ana@example.com'


def test_listagem_vazia(repo):
    assert repo.listar() == []


def test_listar_clientes(repo):
    ana = repo.criar('Ana', 'ana@example.com')
    bia = repo.criar('Bia', 'bia@example.com')
    assert repo.listar() == [ana, bia]


def test_persistencia(repo):
    cliente = repo.criar('Ana', 'ana@example.com')
    assert clientes.Repositorio(repo.caminho).listar() == [cliente]
