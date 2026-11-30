"""Persistência e regras de negócio do cadastro de clientes."""

class Repositorio:
    def __init__(self, caminho):
        self.caminho = caminho

    def criar(self, nome, email):
        raise NotImplementedError

    def listar(self):
        raise NotImplementedError
