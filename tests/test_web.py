"""Testes de integração HTTP sem abrir uma porta de rede."""
from io import BytesIO
from urllib.parse import urlencode
from wsgiref.util import setup_testing_defaults

import pytest
from cadastro.clientes import Repositorio
from cadastro.web import Aplicacao


@pytest.fixture
def app(tmp_path):
    return Aplicacao(Repositorio(tmp_path / 'web.sqlite3'))


def requisicao(app, caminho='/', metodo='GET', dados=None):
    ambiente = {}
    setup_testing_defaults(ambiente)
    corpo = urlencode(dados or {}).encode()
    ambiente.update(PATH_INFO=caminho, REQUEST_METHOD=metodo,
                    CONTENT_LENGTH=str(len(corpo)), **{'wsgi.input': BytesIO(corpo)})
    resposta = {}

    def iniciar(status, cabecalhos):
        resposta.update(status=status, cabecalhos=dict(cabecalhos))

    resposta['html'] = b''.join(app(ambiente, iniciar)).decode()
    return resposta


def test_pagina_inicial(app):
    resposta = requisicao(app)
    assert resposta['status'] == '200 OK'
    assert 'Nenhum cliente cadastrado' in resposta['html']


def test_fluxo_crud(app):
    resposta = requisicao(app, '/clientes', 'POST', {'nome': 'Ana', 'email': 'ana@example.com'})
    assert resposta['status'] == '303 See Other'
    cliente = app.repo.listar()[0]
    assert 'Ana' in requisicao(app)['html']
    caminho = f'/clientes/{cliente.id}/editar'
    assert 'ana@example.com' in requisicao(app, caminho)['html']
    assert requisicao(app, caminho, 'POST', {'nome': 'Maria', 'email': 'maria@example.com'})['status'] == '303 See Other'
    assert 'Maria' in requisicao(app)['html']
    assert requisicao(app, f'/clientes/{cliente.id}/excluir', 'POST')['status'] == '303 See Other'
    assert app.repo.listar() == []


def test_formulario_invalido(app):
    resposta = requisicao(app, '/clientes', 'POST', {'nome': '', 'email': 'inválido'})
    assert resposta['status'] == '400 Bad Request'
    assert 'Informe um nome' in resposta['html']


def test_edicao_invalida(app):
    cliente = app.repo.criar('Ana', 'ana@example.com')
    resposta = requisicao(app, f'/clientes/{cliente.id}/editar', 'POST', {'nome': 'Ana', 'email': 'x'})
    assert resposta['status'] == '400 Bad Request'
    assert 'Informe um e-mail' in resposta['html']
    assert app.repo.buscar(cliente.id) == cliente


@pytest.mark.parametrize('caminho,metodo', [('/nao-existe', 'GET'), ('/clientes/999/editar', 'GET'), ('/clientes/999/excluir', 'POST')])
def test_recurso_inexistente(app, caminho, metodo):
    assert requisicao(app, caminho, metodo)['status'] == '404 Not Found'


def test_exclusao_nao_aceita_get(app):
    cliente = app.repo.criar('Ana', 'ana@example.com')
    assert requisicao(app, f'/clientes/{cliente.id}/excluir')['status'] == '405 Method Not Allowed'
    assert app.repo.buscar(cliente.id) == cliente


def test_escape_html(app):
    app.repo.criar('<script>alert(1)</script>', 'ana@example.com')
    html = requisicao(app)['html']
    assert '<script>alert(1)</script>' not in html
    assert '&lt;script&gt;' in html


def test_criar_app(tmp_path):
    from cadastro.web import criar_app
    app = criar_app(tmp_path / 'novo.sqlite3')
    assert requisicao(app)['status'] == '200 OK'


def test_metodo_invalido(app):
    resposta = requisicao(app, '/clientes')
    assert resposta['status'] == '405 Method Not Allowed'
    assert resposta['cabecalhos']['Allow'] == 'POST'


def test_limite_formulario(app):
    resposta = requisicao(app, '/clientes', 'POST', {'nome': 'a' * 17000, 'email': 'ana@example.com'})
    assert resposta['status'] == '400 Bad Request'
    assert 'Formulário inválido' in resposta['html']
