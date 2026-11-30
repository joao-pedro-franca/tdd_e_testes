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


@pytest.mark.parametrize('nome,email', [('', 'ana@example.com'), ('  ', 'ana@example.com'), ('Ana', 'sem-arroba'), ('Ana', 'a@b'), ('Ana', 'a b@example.com')])
def test_rejeitar_dados_invalidos(repo, nome, email):
    with pytest.raises(ValueError):
        repo.criar(nome, email)
    assert repo.listar() == []


def test_normalizar_dados(repo):
    cliente = repo.criar('  Ana  ', ' ANA@EXAMPLE.COM ')
    assert (cliente.nome, cliente.email) == ('Ana', 'ana@example.com')


def test_email_duplicado(repo):
    repo.criar('Ana', 'ana@example.com')
    with pytest.raises(ValueError, match='já cadastrado'):
        repo.criar('Outra', 'ANA@example.com')
    assert len(repo.listar()) == 1


def test_edicao_preserva_dados_invalidos(repo):
    cliente = repo.criar('Ana', 'ana@example.com')
    with pytest.raises(ValueError):
        repo.atualizar(cliente.id, '', 'ana@example.com')
    assert repo.buscar(cliente.id) == cliente


def test_edicao_email_duplicado(repo):
    ana = repo.criar('Ana', 'ana@example.com')
    bia = repo.criar('Bia', 'bia@example.com')
    with pytest.raises(ValueError, match='já cadastrado'):
        repo.atualizar(bia.id, 'Bia', ana.email)
    assert repo.buscar(bia.id) == bia
