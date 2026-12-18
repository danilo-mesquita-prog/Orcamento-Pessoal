"""Testes automatizados das regras do orçamento pessoal."""

import pytest  # Fornece recursos de teste.
from repositorio import Repositorio, valor_para_centavos, formatar_dinheiro  # Importa funções testadas.


def criar_repo(tmp_path):  # Cria repositório isolado para cada teste.
    return Repositorio(tmp_path / "teste.db")  # Usa banco temporário.


def test_converte_valores_brasileiros():  # Testa conversão de moeda.
    assert valor_para_centavos("12,50") == 1250  # Decimal com vírgula.
    assert valor_para_centavos("1.234,50") == 123450  # Milhar e decimal.
    assert formatar_dinheiro(123450) == "R$ 1.234,50"  # Formatação brasileira.


@pytest.mark.parametrize("valor", ["0", "-5,00", "abc", "12.50", "1,234.50", ""])  # Lista valores inválidos.
def test_recusa_valores_invalidos(valor):  # Verifica rejeição.
    with pytest.raises(ValueError):  # Espera exceção.
        valor_para_centavos(valor)  # Tenta converter.


def test_categoria_duplicada_e_protecao_de_exclusao(tmp_path):  # Testa categoria.
    repo = criar_repo(tmp_path)  # Cria repositório.
    categoria = repo.cadastrar_categoria("Alimentação", "despesa")  # Cadastra categoria.
    with pytest.raises(ValueError):  # Espera erro de duplicidade.
        repo.cadastrar_categoria("alimentação", "despesa")  # Tenta duplicar sem diferença de caixa.
    repo.cadastrar_lancamento("Almoço", "25,00", "2026-12-01", "despesa", categoria)  # Cria lançamento.
    with pytest.raises(ValueError):  # Espera bloqueio de exclusão.
        repo.excluir_categoria(categoria)  # Tenta excluir categoria usada.


def test_categoria_precisa_combinar_com_tipo(tmp_path):  # Testa compatibilidade de categoria.
    repo = criar_repo(tmp_path)  # Cria repositório.
    categoria = repo.cadastrar_categoria("Salário", "receita")  # Categoria de receita.
    with pytest.raises(ValueError):  # Espera erro.
        repo.cadastrar_lancamento("Compra", "10,00", "2026-12-01", "despesa", categoria)  # Usa tipo incompatível.


def test_resumo_e_gastos_por_categoria(tmp_path):  # Testa resumo e agrupamento.
    repo = criar_repo(tmp_path)  # Cria repositório.
    salario = repo.cadastrar_categoria("Salário", "receita")  # Cria receita.
    comida = repo.cadastrar_categoria("Comida", "despesa")  # Cria despesa.
    transporte = repo.cadastrar_categoria("Transporte", "despesa")  # Cria outra despesa.
    repo.cadastrar_lancamento("Pagamento", "2.000,00", "2026-12-05", "receita", salario)  # Registra receita.
    repo.cadastrar_lancamento("Mercado", "150,00", "2026-12-06", "despesa", comida)  # Registra despesa.
    repo.cadastrar_lancamento("Ônibus", "50,00", "2026-12-07", "despesa", transporte)  # Registra despesa.
    resumo = repo.resumo_mes(2026, 12)  # Calcula totais.
    assert resumo == {"receitas": 200000, "despesas": 20000, "saldo": 180000}  # Confere centavos.
    assert repo.gastos_por_categoria(2026, 12)[0]["nome"] == "Comida"  # Maior gasto primeiro.


def test_dezembro_e_janeiro_na_navegacao_de_consultas(tmp_path):  # Testa filtro de virada de ano.
    repo = criar_repo(tmp_path)  # Cria repositório.
    cat = repo.cadastrar_categoria("Extra", "receita")  # Cria categoria.
    repo.cadastrar_lancamento("Dezembro", "10,00", "2026-12-31", "receita", cat)  # Lançamento de dezembro.
    repo.cadastrar_lancamento("Janeiro", "20,00", "2027-01-01", "receita", cat)  # Lançamento de janeiro.
    assert len(repo.listar_lancamentos(2026, 12)) == 1  # Dezembro inclui somente seu registro.
    assert len(repo.listar_lancamentos(2027, 1)) == 1  # Janeiro inclui somente seu registro.


def test_dados_persistem_apos_reabrir_repositorio(tmp_path):  # Testa persistência.
    caminho = tmp_path / "persistencia.db"  # Define arquivo temporário.
    repo = Repositorio(caminho)  # Abre primeiro repositório.
    repo.cadastrar_categoria("Freelance", "receita")  # Salva categoria.
    novo_repo = Repositorio(caminho)  # Simula fechar e abrir o aplicativo.
    assert novo_repo.listar_categorias()[0]["nome"] == "Freelance"  # Confere persistência.


def test_categoria_duplicada_com_acento_em_maiuscula(tmp_path):  # NOCASE do SQLite não cobre acentos.
    repo = criar_repo(tmp_path)  # Cria repositório.
    repo.cadastrar_categoria("Ônibus", "despesa")  # Cadastra com maiúscula acentuada.
    with pytest.raises(ValueError):  # Espera duplicidade.
        repo.cadastrar_categoria("ônibus", "despesa")  # Mesma palavra em minúscula.


def test_data_e_normalizada_e_validada(tmp_path):  # Testa datas.
    repo = criar_repo(tmp_path)  # Cria repositório.
    cat = repo.cadastrar_categoria("Extra", "receita")  # Cria categoria.
    repo.cadastrar_lancamento("Teste", "1,00", "2026-1-5", "receita", cat)  # Data sem zeros.
    assert repo.listar_lancamentos(2026, 1)[0]["data"] == "2026-01-05"  # Fica padronizada.
    for ruim in ["2026-13-01", "20260105", "05/01/2026", ""]:  # Formatos inválidos.
        with pytest.raises(ValueError):  # Espera erro.
            repo.cadastrar_lancamento("Teste", "1,00", ruim, "receita", cat)  # Tenta cadastrar.


def test_recusa_digitos_nao_ascii():  # \d aceitaria outros alfabetos.
    with pytest.raises(ValueError):  # Espera erro.
        valor_para_centavos("١٢,٥٠")  # Dígitos arábico-índicos.


def test_janela_principal_mostra_resumo(tmp_path):  # Teste de fumaça da interface PySide6.
    pytest.importorskip("PySide6")  # Ignora se PySide6 não estiver instalado.
    import os  # Define plataforma sem tela.
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")  # Roda sem monitor.
    from datetime import date  # Mês atual.
    from PySide6.QtWidgets import QApplication  # Aplicação Qt.
    from telas.principal import JanelaPrincipal  # Janela testada.
    app = QApplication.instance() or QApplication([])  # Reaproveita ou cria.
    repo = criar_repo(tmp_path)  # Banco temporário.
    sal = repo.cadastrar_categoria("Salário", "receita")  # Categoria.
    com = repo.cadastrar_categoria("Comida", "despesa")  # Categoria.
    hoje = date.today().isoformat()  # Data de hoje.
    repo.cadastrar_lancamento("Pagamento", "1.000,00", hoje, "receita", sal)  # Receita.
    repo.cadastrar_lancamento("Mercado", "1.500,00", hoje, "despesa", com)  # Despesa maior.
    janela = JanelaPrincipal(repo)  # Cria janela.
    assert janela.cartao_receitas.valor.text() == "R$ 1.000,00"  # Receitas.
    assert janela.cartao_saldo.valor.text() == "-R$ 500,00"  # Saldo negativo.
    assert janela.tabela.rowCount() == 2  # Duas linhas.
    janela.mudar_mes(-12)  # Navega um ano atrás.
    assert janela.tabela.rowCount() == 0  # Mês vazio.
    assert app is not None  # Mantém referência.
