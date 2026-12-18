"""Regras de negócio e consultas SQL do orçamento pessoal."""

import re  # Valida o formato brasileiro de valores.
import sqlite3  # Trata erros e acessa recursos do SQLite.
from datetime import datetime  # Valida datas de forma estrita.
from banco import transacao, inicializar_banco  # Importa a camada de banco.


FORMATO_VALOR = re.compile(r"(?:[0-9]+|[0-9]{1,3}(?:\.[0-9]{3})+)(?:,[0-9]{1,2})?")  # Só dígitos ASCII (\d aceitaria outros alfabetos).


def valor_para_centavos(texto):  # Converte valor brasileiro para centavos inteiros.
    valor = str(texto).strip().replace("R$", "").replace(" ", "")  # Limpa símbolo e espaços.
    if not FORMATO_VALOR.fullmatch(valor):  # Confere formato 12,50 ou 1.234,50.
        raise ValueError("Digite um valor válido, como 12,50 ou 1.234,50.")  # Rejeita texto e formato incorreto.
    normalizado = valor.replace(".", "").replace(",", ".")  # Remove milhar e ajusta decimal.
    partes = normalizado.split(".")  # Separa reais e centavos.
    reais = int(partes[0])  # Converte a parte inteira.
    centavos = int((partes[1] if len(partes) > 1 else "0").ljust(2, "0"))  # Completa os centavos.
    total = reais * 100 + centavos  # Calcula tudo em centavos.
    if total <= 0:  # Não aceita zero ou valor negativo.
        raise ValueError("O valor precisa ser maior que zero.")  # Informa o erro.
    return total  # Retorna inteiro em centavos.


def formatar_dinheiro(centavos):  # Formata centavos no padrão monetário brasileiro.
    valor = int(centavos)  # Garante número inteiro.
    sinal = "-" if valor < 0 else ""  # Trata saldo negativo.
    valor = abs(valor)  # Usa valor absoluto para formatar.
    reais, centavos_restantes = divmod(valor, 100)  # Separa reais e centavos.
    reais_formatados = f"{reais:,}".replace(",", ".")  # Formata separador de milhar.
    return f"{sinal}R$ {reais_formatados},{centavos_restantes:02d}"  # Monta a moeda brasileira.


def normalizar_data(texto):  # Valida a data e devolve sempre AAAA-MM-DD.
    try:  # Confere data real.
        return datetime.strptime(str(texto).strip(), "%Y-%m-%d").date().isoformat()  # Normaliza (2026-1-5 vira 2026-01-05).
    except ValueError as erro:  # Captura data incorreta.
        raise ValueError("Data inválida. Use o formato AAAA-MM-DD.") from erro  # Mensagem clara.


def limites_do_mes(ano, mes):  # Calcula [início, fim) do mês, com virada de ano.
    ano, mes = int(ano), int(mes)  # Garante inteiros.
    inicio = f"{ano:04d}-{mes:02d}-01"  # Primeiro dia do mês.
    fim = f"{ano + 1:04d}-01-01" if mes == 12 else f"{ano:04d}-{mes + 1:02d}-01"  # Primeiro dia do mês seguinte.
    return inicio, fim  # Devolve o intervalo.


class Repositorio:  # Centraliza acesso ao banco e regras de negócio.
    def __init__(self, caminho_banco=None):  # Recebe caminho opcional para testes.
        self.caminho_banco = caminho_banco  # Guarda caminho escolhido.
        inicializar_banco(caminho_banco)  # Garante que as tabelas existam.

    def _conectar(self):  # Abre transação usando o banco deste repositório.
        return transacao(self.caminho_banco)  # Commit automático e fechamento garantido.

    def cadastrar_categoria(self, nome, tipo):  # Cadastra uma categoria.
        nome = str(nome).strip()  # Remove espaços extras.
        tipo = str(tipo).strip().lower()  # Normaliza o tipo.
        if not nome:  # Verifica nome vazio.
            raise ValueError("Informe o nome da categoria.")  # Interrompe cadastro inválido.
        if tipo not in ("receita", "despesa"):  # Confere tipo permitido.
            raise ValueError("O tipo deve ser receita ou despesa.")  # Interrompe tipo inválido.
        try:  # Trata nome repetido.
            with self._conectar() as conexao:  # Abre conexão.
                existentes = [linha["nome"].casefold() for linha in conexao.execute("SELECT nome FROM categorias")]  # NOCASE do SQLite só ignora caixa ASCII; casefold cobre acentos (Ônibus/ônibus).
                if nome.casefold() in existentes:  # Detecta duplicidade sem diferenciar caixa.
                    raise ValueError("Já existe uma categoria com esse nome.")  # Mensagem amigável.
                cursor = conexao.execute("INSERT INTO categorias (nome, tipo) VALUES (?, ?)", (nome, tipo))  # Usa parâmetros SQL.
                return cursor.lastrowid  # Retorna o ID criado.
        except sqlite3.IntegrityError as erro:  # Captura duplicidade de última instância.
            raise ValueError("Já existe uma categoria com esse nome.") from erro  # Mostra mensagem amigável.

    def listar_categorias(self, tipo=None):  # Lista categorias, opcionalmente filtradas por tipo.
        with self._conectar() as conexao:  # Abre conexão.
            if tipo:  # Aplica filtro quando informado.
                linhas = conexao.execute("SELECT * FROM categorias WHERE tipo = ? ORDER BY nome COLLATE NOCASE", (tipo,)).fetchall()  # Consulta parametrizada.
            else:  # Lista todas.
                linhas = conexao.execute("SELECT * FROM categorias ORDER BY tipo, nome COLLATE NOCASE").fetchall()  # Consulta ordenada.
        return [dict(linha) for linha in linhas]  # Converte linhas em dicionários.

    def excluir_categoria(self, categoria_id):  # Exclui categoria somente se não tiver lançamentos.
        with self._conectar() as conexao:  # Abre conexão.
            quantidade = conexao.execute("SELECT COUNT(*) FROM lancamentos WHERE categoria_id = ?", (categoria_id,)).fetchone()[0]  # Verifica vínculos.
            if quantidade:  # Impede excluir categoria utilizada.
                raise ValueError("Não é possível excluir: a categoria possui lançamentos.")  # Informa o motivo.
            cursor = conexao.execute("DELETE FROM categorias WHERE id = ?", (categoria_id,))  # Exclui com parâmetro.
            return cursor.rowcount > 0  # Informa se removeu.

    def cadastrar_lancamento(self, descricao, valor, data_lancamento, tipo, categoria_id):  # Registra receita ou despesa.
        descricao = str(descricao).strip()  # Limpa a descrição.
        tipo = str(tipo).strip().lower()  # Normaliza tipo.
        if not descricao:  # Valida descrição.
            raise ValueError("Informe a descrição do lançamento.")  # Interrompe sem descrição.
        if tipo not in ("receita", "despesa"):  # Valida tipo.
            raise ValueError("Tipo de lançamento inválido.")  # Interrompe tipo desconhecido.
        data_iso = normalizar_data(data_lancamento)  # Valida e padroniza a data.
        try:  # Converte texto ou aceita centavos inteiros.
            centavos = valor_para_centavos(valor) if isinstance(valor, str) else int(valor)  # Texto vira centavos.
        except (TypeError, ValueError) as erro:  # Valor não numérico.
            raise ValueError(str(erro) if isinstance(valor, str) else "Valor inválido.") from erro  # Mantém a mensagem amigável.
        if centavos <= 0:  # Não permite zero ou negativo.
            raise ValueError("O valor precisa ser maior que zero.")  # Informa erro.
        with self._conectar() as conexao:  # Abre conexão.
            categoria = conexao.execute("SELECT tipo FROM categorias WHERE id = ?", (categoria_id,)).fetchone()  # Busca tipo da categoria.
            if categoria is None:  # Confere se categoria existe.
                raise ValueError("Categoria não encontrada.")  # Interrompe.
            if categoria["tipo"] != tipo:  # Confere compatibilidade.
                raise ValueError("A categoria precisa ser do mesmo tipo do lançamento.")  # Impede tipo incompatível.
            cursor = conexao.execute("INSERT INTO lancamentos (descricao, valor_centavos, data, tipo, categoria_id) VALUES (?, ?, ?, ?, ?)", (descricao, centavos, data_iso, tipo, categoria_id))  # Insere com parâmetros.
            return cursor.lastrowid  # Retorna ID.

    def listar_lancamentos(self, ano, mes):  # Lista lançamentos de um mês, mais recente primeiro.
        inicio, fim = limites_do_mes(ano, mes)  # Intervalo do mês.
        with self._conectar() as conexao:  # Abre conexão.
            linhas = conexao.execute("""SELECT l.*, c.nome AS categoria_nome
                FROM lancamentos l JOIN categorias c ON c.id = l.categoria_id
                WHERE l.data >= ? AND l.data < ? ORDER BY l.data DESC, l.id DESC""", (inicio, fim)).fetchall()  # Consulta parametrizada.
        return [dict(linha) for linha in linhas]  # Retorna dicionários.

    def excluir_lancamento(self, lancamento_id):  # Remove um lançamento.
        with self._conectar() as conexao:  # Abre conexão.
            cursor = conexao.execute("DELETE FROM lancamentos WHERE id = ?", (lancamento_id,))  # Remove por ID.
            return cursor.rowcount > 0  # Retorna se removeu.

    def resumo_mes(self, ano, mes):  # Calcula receitas, despesas e saldo do mês.
        inicio, fim = limites_do_mes(ano, mes)  # Intervalo do mês.
        with self._conectar() as conexao:  # Abre conexão.
            linhas = conexao.execute("""SELECT tipo, COALESCE(SUM(valor_centavos), 0) AS total
                FROM lancamentos WHERE data >= ? AND data < ? GROUP BY tipo""", (inicio, fim)).fetchall()  # Soma por tipo.
        totais = {linha["tipo"]: linha["total"] for linha in linhas}  # Organiza resultados.
        receitas = int(totais.get("receita", 0))  # Total recebido.
        despesas = int(totais.get("despesa", 0))  # Total gasto.
        return {"receitas": receitas, "despesas": despesas, "saldo": receitas - despesas}  # Devolve resumo.

    def gastos_por_categoria(self, ano, mes):  # Soma despesas por categoria do maior para o menor.
        inicio, fim = limites_do_mes(ano, mes)  # Intervalo do mês.
        with self._conectar() as conexao:  # Abre conexão.
            linhas = conexao.execute("""SELECT c.nome, SUM(l.valor_centavos) AS total
                FROM lancamentos l JOIN categorias c ON c.id = l.categoria_id
                WHERE l.tipo = 'despesa' AND l.data >= ? AND l.data < ?
                GROUP BY c.id, c.nome ORDER BY total DESC, c.nome""", (inicio, fim)).fetchall()  # Consulta despesas agrupadas.
        return [dict(linha) for linha in linhas]  # Retorna lista ordenada.
