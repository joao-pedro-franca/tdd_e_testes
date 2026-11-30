"""Interface web WSGI do cadastro."""

class Aplicacao:
    def __init__(self, repo):
        self.repo = repo

    def __call__(self, environ, start_response):
        raise NotImplementedError
