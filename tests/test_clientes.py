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


def test_buscar_cliente(repo):
    cliente = repo.criar('Ana', 'ana@example.com')
    assert repo.buscar(cliente.id) == cliente
    assert repo.buscar(999) is None


def test_atualizar_cliente(repo):
    cliente = repo.criar('Ana', 'ana@example.com')
    atualizado = repo.atualizar(cliente.id, 'Ana Maria', 'maria@example.com')
    assert atualizado == repo.buscar(cliente.id)
    assert atualizado.nome == 'Ana Maria'
    assert atualizado.email == 'maria@example.com'


def test_excluir_cliente(repo):
    cliente = repo.criar('Ana', 'ana@example.com')
    assert repo.excluir(cliente.id) is True
    assert repo.buscar(cliente.id) is None
    assert repo.excluir(cliente.id) is False


def test_atualizar_inexistente(repo):
    assert repo.atualizar(999, 'Ana', 'ana@example.com') is None
