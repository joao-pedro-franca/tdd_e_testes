# Cadastro de clientes | Testes e TDD

Atividade individual de Engenharia de Software sobre testes automatizados e desenvolvimento orientado a testes (Test-Driven Development).

| Identificação | Dados |
| --- | --- |
| Instituição | Universidade Estadual de Santa Cruz (UESC) |
| Curso | Ciência da Computação |
| Discente | João Pedro França Chaves Oliveira |
| Docente | Marcelo Ossamu Honda |

## 1. Sobre o projeto

Aplicação web local para cadastrar, listar, consultar, editar e excluir clientes. Os registros são armazenados em SQLite, com identificador numérico, nome e e-mail. O sistema valida os campos, normaliza o e-mail e impede registros com e-mail duplicado.

O projeto utiliza Python, HTML, CSS, SQLite, WSGI, pytest, pytest-cov, Git e pydoc. O servidor e o banco fazem parte da biblioteca padrão do Python, portanto a execução da aplicação não requer instalação de frameworks.

## 2. Como executar

**Pré-requisito:** Python 3.10 ou superior. O projeto foi verificado com Python 3.13.5.

```bash
git clone https://github.com/joao-pedro-franca/tdd_e_testes.git
cd tdd_e_testes
python -m cadastro
```

Abra [http://127.0.0.1:8000](http://127.0.0.1:8000) no navegador. Cadastre um cliente usando nome e e-mail; a lista oferece as opções Editar e Excluir. O arquivo `clientes.sqlite3` será criado automaticamente e os registros serão mantidos entre execuções. Pressione Ctrl+C para encerrar o servidor.

Caso a porta esteja ocupada, execute `python -m cadastro --porta 8080`. Para usar outro banco, informe `--banco outro.sqlite3`. Em sistemas nos quais o comando Python é `python3`, substitua `python` por `python3`.

## 3. Testes automatizados

Crie um ambiente virtual (recomendado):

```bash
python -m venv .venv
```

Ative-o com `.venv\Scripts\activate` no Windows (Prompt de Comando), ou `source .venv/bin/activate` no Linux/macOS. Em seguida:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m pytest --cov=cadastro.clientes --cov=cadastro.web --cov-report=term-missing
```

Resultado da verificação local: **29 testes aprovados**, com **100% de cobertura de instruções nos módulos `cadastro.clientes` e `cadastro.web`** (127 instruções medidas, nenhuma descoberta). Isso não equivale a cobertura de todos os caminhos ou ausência de defeitos. O módulo de inicialização do servidor não integra a métrica; a execução real do servidor também foi verificada separadamente.

Os testes usam bancos temporários, independentes do banco de uso da aplicação. O fluxo HTTP é testado diretamente pela interface WSGI. O workflow em `.github/workflows/testes.yml` configura a execução automática em pushes e pull requests no GitHub.

## 4. Desenvolvimento orientado a testes

O ciclo Red, Green, Refactor orienta a evolução do projeto:

- Red: definir um comportamento esperado e observar a falha;
- Green: implementar o comportamento e executar novamente os testes;
- Refactor: melhorar a organização sem alterar o comportamento verificado.

O histórico Git contém commits de teste anteriores à implementação de cada conjunto de funcionalidades. Consulte [Evidências dos ciclos](docs/tdd.md) para os resultados observados e comandos de reprodução. Alguns commits intermediários falham de propósito; a versão final deve passar em todos os testes.

## 5. Documentação

As classes e funções públicas possuem docstrings. A referência HTML gerada pelo `pydoc` está em [docs/index.html](docs/index.html). Para visualizá-la, abra esse arquivo no navegador após clonar o projeto. Alternativamente, inicie um servidor de documentação:

```bash
python -m http.server 8001 --bind 127.0.0.1 --directory docs
```

Abra [http://127.0.0.1:8001](http://127.0.0.1:8001). Para gerar novamente a referência, na raiz execute:

```bash
python -m pydoc -w cadastro.clientes cadastro.web cadastro.__main__
```

O comando gera três arquivos HTML no diretório atual. Para consultar docstrings diretamente, execute `python -m pydoc cadastro.clientes`.

## 6. Estrutura

```text
tdd_e_testes/
├── cadastro/              # Modelo, persistência e interface web
├── tests/                 # Testes automatizados
├── docs/                  # Documentação HTML e evidências TDD
├── relatorio/             # Relatório acadêmico em PDF
├── .github/workflows/     # Integração contínua
├── .gitignore
├── pyproject.toml
├── requirements-dev.txt
└── README.md
```

## 7. Relatório e escopo

[Relatório da atividade](relatorio/relatorio_tdd.pdf).

Trata-se de um fragmento acadêmico para uso local. Não há autenticação, controle de acesso, proteção CSRF ou configuração de produção. Não disponibilize o servidor publicamente nem use dados pessoais reais em demonstrações.
