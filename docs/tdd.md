# Evidências dos ciclos TDD

Os números abaixo foram obtidos pela execução de `python -m pytest -q` durante a construção do projeto. Os identificadores são commits do próprio histórico Git.

| Iteração | Red | Green | Resultado |
| --- | --- | --- | --- |
| 1. Criação e listagem | `1479303` | `f0f7033` | 4 falhas esperadas; 4 aprovações |
| 2. Busca, edição e exclusão | `ffcbbd2` | `848f04e` | 4 falhas e 4 aprovações; 8 aprovações |
| 3. Validação e unicidade | `0112126` | `0b38949` | 9 falhas e 8 aprovações; 17 aprovações |
| 4. Interface HTTP | `03c6457` | `9b18dc8` | 9 falhas e 17 aprovações; 26 aprovações |

Refatorações verificadas: `422e383` centraliza a abertura de conexões (4 testes aprovados); `c328562` reutiliza a conversão de linhas em registros (17 aprovados); `a2b840e` centraliza os redirecionamentos HTTP (26 aprovados). As regras comuns de validação também foram concentradas em uma única função na terceira iteração. Ao final, três testes complementares elevaram a suíte a 29 casos aprovados.

## Exemplo de teste escrito antes da implementação

```python
def test_atualizar_cliente(repo):
    cliente = repo.criar('Ana', 'ana@example.com')
    atualizado = repo.atualizar(cliente.id, 'Ana Maria', 'maria@example.com')
    assert atualizado == repo.buscar(cliente.id)
    assert atualizado.nome == 'Ana Maria'
    assert atualizado.email == 'maria@example.com'
```

Na fase Red, o método `atualizar` ainda não existia e o teste falhou com `AttributeError`. Na fase Green, o método passou a executar um `UPDATE` parametrizado e devolver o registro atualizado. A leitura posterior permite verificar que a alteração foi realmente persistida.

## Como reproduzir

Após instalar `requirements-dev.txt`, crie uma árvore de trabalho separada para inspecionar um commit sem modificar a versão final:

```bash
git worktree add --detach ../tdd-red ffcbbd2
cd ../tdd-red
python -m pytest -q
```

Resultado esperado: quatro falhas e quatro aprovações. Para repetir a fase Green:

```bash
git checkout 848f04e
python -m pytest -q
```

Resultado esperado: oito aprovações. Retorne à pasta principal e remova a árvore temporária:

```bash
cd ../tdd_e_testes
git worktree remove ../tdd-red
```

## Verificação final

Ambiente local: Python 3.13.5, pytest 9.0.2, pytest-cov 7.0.0.

```text
Name                   Stmts   Miss  Cover
cadastro/clientes.py      52      0   100%
cadastro/web.py           75      0   100%
TOTAL                    127      0   100%
29 passed
```

A métrica é cobertura de instruções dos dois módulos indicados. O teste de fumaça do servidor real retornou HTTP 200 na página inicial, HTTP 303 após o cadastro e apresentou o nome cadastrado na listagem.
