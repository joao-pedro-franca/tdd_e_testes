"""Inicia o servidor de desenvolvimento na máquina local."""
from argparse import ArgumentParser
from wsgiref.simple_server import make_server

from cadastro.web import criar_app


def main():
    """Interpreta os argumentos e serve a aplicação em localhost."""
    parser = ArgumentParser(description='Cadastro de clientes')
    parser.add_argument('--porta', type=int, default=8000)
    parser.add_argument('--banco', default='clientes.sqlite3')
    args = parser.parse_args()
    with make_server('127.0.0.1', args.porta, criar_app(args.banco)) as servidor:
        print(f'Cadastro disponível em http://127.0.0.1:{args.porta}', flush=True)
        try:
            servidor.serve_forever()
        except KeyboardInterrupt:
            print('\nServidor encerrado.')


if __name__ == '__main__':
    main()
