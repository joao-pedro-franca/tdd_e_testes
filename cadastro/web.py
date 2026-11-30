"""Interface web WSGI: roteamento, formulários e respostas HTML."""
from html import escape
import re
from urllib.parse import parse_qs

from cadastro.clientes import Repositorio


ESTILO = '''
*{box-sizing:border-box}body{margin:0;background:#f3f5f8;color:#1e293b;font:16px system-ui,sans-serif}
header{background:#20354d;color:white;padding:24px max(5%,calc((100% - 1000px)/2))}
header h1{margin:0;font-size:26px}header p{margin:6px 0 0;color:#dbe5ee}
main{max-width:1000px;margin:32px auto;padding:0 20px}section{background:white;border:1px solid #dce2e9;border-radius:12px;padding:24px;margin-bottom:24px}
h2{margin-top:0;font-size:21px}label{display:block;font-weight:600;margin-bottom:6px}input{width:100%;border:1px solid #aab7c6;border-radius:6px;padding:11px;font:inherit}
.campos{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:18px}button,.botao{display:inline-block;background:#245d91;color:white;border:0;border-radius:6px;padding:10px 15px;font:inherit;cursor:pointer;text-decoration:none}
button:hover,.botao:hover{filter:brightness(.9)}.secundario{background:#e7eef5;color:#20354d}.excluir{background:#fbe9e7;color:#982b25}.acoes{display:flex;gap:8px;flex-wrap:wrap}.acoes form{margin:0}table{width:100%;border-collapse:collapse}th,td{text-align:left;padding:13px 10px;border-bottom:1px solid #e2e8f0;overflow-wrap:anywhere}th{color:#526276;font-size:14px}.tabela{overflow-x:auto}.erro{background:#fbe9e7;color:#982b25;padding:12px;border-radius:6px}.vazio{color:#526276}footer{color:#526276;font-size:13px;text-align:center;padding:20px}
@media(max-width:600px){.campos{grid-template-columns:1fr}section{padding:16px}}
'''


def pagina(titulo, conteudo):
    """Monta o documento HTML com estilo compartilhado."""
    return f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(titulo)}</title>
<style>{ESTILO}</style></head><body><header><h1>Cadastro de clientes</h1>
<p>Gerenciamento de registros</p></header><main>{conteudo}</main>
<footer>Ciência da Computação | UESC</footer></body></html>'''


def formulario(acao, nome='', email='', erro='', editar=False):
    """Renderiza campos de criação ou edição, preservando valores em caso de erro."""
    aviso = f'<p class="erro" role="alert">{escape(erro)}</p>' if erro else ''
    titulo = 'Editar cliente' if editar else 'Novo cliente'
    botao = 'Salvar alterações' if editar else 'Cadastrar cliente'
    cancelar = '<a class="botao secundario" href="/">Cancelar</a>' if editar else ''
    return f'''<section><h2>{titulo}</h2>{aviso}<form method="post" action="{acao}">
<div class="campos"><div><label for="nome">Nome</label><input id="nome" name="nome" maxlength="120" required value="{escape(nome)}"></div>
<div><label for="email">E-mail</label><input id="email" name="email" type="email" maxlength="254" required value="{escape(email)}"></div></div>
<button type="submit">{botao}</button> {cancelar}</form></section>'''


def lista_clientes(clientes):
    """Exibe clientes e ações; escapa os dados fornecidos pelo usuário."""
    linhas = ''.join(f'''<tr><td>{c.id}</td><td>{escape(c.nome)}</td><td>{escape(c.email)}</td>
<td><div class="acoes"><a class="botao secundario" href="/clientes/{c.id}/editar">Editar</a>
<form method="post" action="/clientes/{c.id}/excluir" onsubmit="return confirm('Excluir este cliente?')">
<button class="excluir" type="submit">Excluir</button></form></div></td></tr>''' for c in clientes)
    tabela = f'<div class="tabela"><table><thead><tr><th>ID</th><th>Nome</th><th>E-mail</th><th>Ações</th></tr></thead><tbody>{linhas}</tbody></table></div>' if clientes else '<p class="vazio">Nenhum cliente cadastrado.</p>'
    return f'<section><h2>Clientes cadastrados ({len(clientes)})</h2>{tabela}</section>'


def redirecionar():
    """Retorna a resposta Post/Redirect/Get para a página inicial."""
    return '303 See Other', '', [('Location', '/')]


def dados_formulario(environ):
    """Lê dados de formulário, limitando o tamanho do corpo a 16 KiB."""
    try:
        tamanho = int(environ.get('CONTENT_LENGTH') or 0)
        if not 0 <= tamanho <= 16384:
            raise ValueError
        dados = parse_qs(environ['wsgi.input'].read(tamanho).decode('utf-8'), keep_blank_values=True)
    except (ValueError, UnicodeError) as erro:
        raise ValueError('Formulário inválido.') from erro
    return dados.get('nome', [''])[0], dados.get('email', [''])[0]


class Aplicacao:
    """Aplicação WSGI independente do servidor HTTP e do caminho do banco."""

    def __init__(self, repo):
        """Recebe o repositório, permitindo isolamento em testes."""
        self.repo = repo

    def inicial(self, nome='', email='', erro=''):
        """Compõe a página inicial com formulário e lista atualizada."""
        return pagina('Cadastro de clientes', formulario('/clientes', nome, email, erro) + lista_clientes(self.repo.listar()))

    def __call__(self, environ, start_response):
        """Processa uma requisição WSGI e devolve a resposta em UTF-8."""
        metodo, caminho = environ['REQUEST_METHOD'], environ['PATH_INFO']
        status, html, extras = self.rota(metodo, caminho, environ)
        corpo = html.encode('utf-8')
        start_response(status, [('Content-Type', 'text/html; charset=utf-8'), ('Content-Length', str(len(corpo))), *extras])
        return [corpo]

    def rota(self, metodo, caminho, environ):
        """Resolve rotas e aplica regras de criação, atualização e remoção."""
        if caminho == '/' and metodo == 'GET':
            return '200 OK', self.inicial(), []
        if caminho == '/clientes' and metodo == 'POST':
            nome = email = ''
            try:
                nome, email = dados_formulario(environ)
                self.repo.criar(nome, email)
            except ValueError as erro:
                return '400 Bad Request', self.inicial(nome, email, str(erro)), []
            return redirecionar()
        match = re.fullmatch(r'/clientes/([0-9]{1,18})/(editar|excluir)', caminho)
        if match:
            identificador, acao = int(match[1]), match[2]
            if acao == 'editar' and metodo in ('GET', 'POST'):
                cliente = self.repo.buscar(identificador)
                if cliente:
                    if metodo == 'GET':
                        return '200 OK', pagina('Editar cliente', formulario(caminho, cliente.nome, cliente.email, editar=True)), []
                    nome = email = ''
                    try:
                        nome, email = dados_formulario(environ)
                        if self.repo.atualizar(identificador, nome, email):
                            return redirecionar()
                    except ValueError as erro:
                        return '400 Bad Request', pagina('Editar cliente', formulario(caminho, nome, email, str(erro), editar=True)), []
            elif acao == 'excluir' and metodo == 'POST':
                if self.repo.excluir(identificador):
                    return redirecionar()
            else:
                permitidos = 'GET, POST' if acao == 'editar' else 'POST'
                return '405 Method Not Allowed', pagina('Método não permitido', '<p>Método não permitido.</p>'), [('Allow', permitidos)]
        elif caminho in ('/', '/clientes'):
            return '405 Method Not Allowed', pagina('Método não permitido', '<p>Método não permitido.</p>'), [('Allow', 'GET' if caminho == '/' else 'POST')]
        return '404 Not Found', pagina('Não encontrado', '<section><h2>Registro ou página não encontrado.</h2><a href="/">Voltar</a></section>'), []


def criar_app(caminho='clientes.sqlite3'):
    """Cria a aplicação com um banco SQLite no caminho informado."""
    return Aplicacao(Repositorio(caminho))
