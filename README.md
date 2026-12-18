# Orçamento Pessoal — PySide6 + SQLite

Aplicativo desktop para registrar receitas e despesas, organizar categorias,
acompanhar o saldo mensal e visualizar os gastos por categoria.

## 1. Requisitos

- Python 3.10 ou superior (recomendado Python 3.12).
- PySide6 (Qt) para a interface gráfica.
- SQLite, incluído na biblioteca padrão do Python.
- Pytest para executar os testes.

## 2. Instalação

Abra o terminal dentro da pasta do projeto e execute:

```bash
python -m pip install -r requirements.txt
```

Ou instale os pacotes separadamente:

```bash
python -m pip install PySide6 pytest
```

## 3. Executar

```bash
python main.py
```

O banco `orcamento.db` será criado automaticamente na pasta do projeto.
Os dados continuam salvos depois que o aplicativo é fechado.

## 4. Funcionalidades

- Cadastro de categorias do tipo receita ou despesa.
- Não permite nomes de categorias repetidos.
- Impede excluir categorias que já possuem lançamentos.
- Cadastro de lançamentos com descrição, valor, data, tipo e categoria.
- Aceita valores brasileiros como `12,50` e `1.234,50`.
- Guarda valores monetários em centavos inteiros.
- Lista lançamentos do mês, do mais recente para o mais antigo.
- Permite remover lançamentos.
- Navegação entre meses e anos, inclusive dezembro/janeiro.
- Painel com receitas, despesas e saldo; saldo negativo fica destacado.
- Gráfico de barras dos gastos por categoria, do maior para o menor.
- Mensagem quando não há despesas no mês.
- Dados armazenados permanentemente em SQLite.

## 5. Testes

Execute:

```bash
python -m pytest
```

Os testes verificam conversão monetária, validações, categorias, lançamentos,
resumo mensal, agrupamento de despesas, virada de ano e persistência.

## 6. Organização

- `banco.py`: conexão e criação das tabelas SQLite.
- `modelos.py`: modelos de categoria e lançamento.
- `repositorio.py`: regras de negócio e consultas SQL parametrizadas.
- `tema.py`: cores e estilo QSS.
- `componentes.py`: cartões, botões e gráfico de barras.
- `telas/principal.py`: janela principal e diálogos.
- `main.py`: inicialização da aplicação.
- `tests/`: testes automatizados.

## 7. Banco de dados

O banco `orcamento.db` é criado automaticamente na primeira execução.
Ele não está incluído no ZIP de entrega, para que cada computador crie seu
próprio banco limpo.

## 8. Desafios opcionais

O enunciado lista como opcionais exportação CSV, edição de lançamentos,
orçamento planejado por categoria e alternância de tema. Eles não fazem parte
desta versão básica.

## 9. Correções desta versão

- Conexões SQLite agora são fechadas (o `with` sozinho só confirma a transação).
- Categorias duplicadas com acento/maiúscula (Ônibus/ônibus) agora são recusadas.
- Datas são validadas estritamente e salvas como AAAA-MM-DD.
- Valores só aceitam dígitos 0-9.
- Confirmação antes de remover lançamento; após salvar, a tela vai para o mês do lançamento.
