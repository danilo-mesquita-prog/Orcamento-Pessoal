"""Tela principal e diálogos do aplicativo de orçamento pessoal (PySide6)."""

from datetime import date  # Obtém o mês atual.

from PySide6.QtCore import QDate, Qt  # Datas e constantes do Qt.
from PySide6.QtGui import QBrush, QColor  # Cores de itens da tabela.
from PySide6.QtWidgets import (  # Widgets usados nas telas.
    QAbstractItemView, QComboBox, QDateEdit, QDialog, QFormLayout, QFrame, QHBoxLayout,
    QHeaderView, QLabel, QLineEdit, QListWidget, QListWidgetItem, QMainWindow,
    QMessageBox, QScrollArea, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)

from componentes import CartaoResumo, GraficoBarras, botao  # Componentes reutilizáveis.
from repositorio import Repositorio, formatar_dinheiro  # Regras de negócio.
from tema import COR_VERDE, COR_VERMELHO  # Cores.

NOMES_MESES = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]  # Nomes dos meses.


def aviso_erro(pai, mensagem):  # Mostra erro de validação.
    QMessageBox.warning(pai, "Atenção", mensagem)  # Caixa de aviso.


def combo_tipo():  # Cria o seletor receita/despesa.
    combo = QComboBox()  # Cria combo.
    combo.addItem("Despesa", "despesa")  # Texto visível + valor interno.
    combo.addItem("Receita", "receita")  # Texto visível + valor interno.
    return combo  # Devolve combo.


class DialogoCategorias(QDialog):  # Cadastro e exclusão de categorias.
    def __init__(self, repo, pai=None):  # Recebe repositório e janela pai.
        super().__init__(pai)  # Inicializa o diálogo.
        self.repo = repo  # Guarda repositório.
        self.setWindowTitle("Categorias")  # Título.
        self.setModal(True)  # Bloqueia a janela principal.
        self.resize(420, 480)  # Tamanho inicial.
        self.nome = QLineEdit()  # Campo de nome.
        self.nome.setPlaceholderText("Nome da categoria")  # Dica.
        self.nome.returnPressed.connect(self.salvar)  # Enter cadastra.
        self.tipo = combo_tipo()  # Campo de tipo.
        self.lista = QListWidget()  # Categorias existentes.
        layout = QVBoxLayout(self)  # Layout principal.
        form = QFormLayout()  # Formulário.
        form.addRow("Nome", self.nome)  # Linha do nome.
        form.addRow("Tipo", self.tipo)  # Linha do tipo.
        layout.addLayout(form)  # Adiciona formulário.
        layout.addWidget(botao("Cadastrar", self.salvar, primario=True))  # Botão cadastrar.
        layout.addWidget(self.lista, 1)  # Lista ocupa o espaço restante.
        rodape = QHBoxLayout()  # Botões inferiores.
        rodape.addWidget(botao("Excluir selecionada", self.excluir, nome="perigo"))  # Excluir.
        rodape.addStretch(1)  # Empurra o botão fechar.
        rodape.addWidget(botao("Fechar", self.accept))  # Fechar.
        layout.addLayout(rodape)  # Adiciona rodapé.
        self.carregar()  # Carrega dados iniciais.

    def carregar(self):  # Atualiza a lista de categorias.
        self.lista.clear()  # Limpa itens.
        for categoria in self.repo.listar_categorias():  # Percorre categorias.
            item = QListWidgetItem(f"{categoria['nome']}  ({categoria['tipo']})")  # Texto do item.
            item.setData(Qt.ItemDataRole.UserRole, categoria["id"])  # Guarda o ID.
            self.lista.addItem(item)  # Adiciona à lista.

    def salvar(self):  # Cadastra nova categoria.
        try:  # Tenta cadastrar.
            self.repo.cadastrar_categoria(self.nome.text(), self.tipo.currentData())  # Salva no banco.
        except ValueError as erro:  # Trata validação.
            aviso_erro(self, str(erro))  # Mostra erro.
            return  # Interrompe.
        self.nome.clear()  # Limpa nome.
        self.nome.setFocus()  # Pronto para a próxima.
        self.carregar()  # Atualiza lista.

    def excluir(self):  # Exclui a categoria selecionada.
        item = self.lista.currentItem()  # Item selecionado.
        if item is None:  # Nada selecionado.
            aviso_erro(self, "Selecione uma categoria na lista.")  # Orienta.
            return  # Interrompe.
        try:  # Tenta excluir.
            self.repo.excluir_categoria(item.data(Qt.ItemDataRole.UserRole))  # Aplica regra de negócio.
        except ValueError as erro:  # Categoria vinculada.
            aviso_erro(self, str(erro))  # Mostra erro.
            return  # Interrompe.
        self.carregar()  # Atualiza lista.


class DialogoLancamento(QDialog):  # Formulário de novo lançamento.
    def __init__(self, repo, ano, mes, pai=None):  # Recebe repositório e mês exibido.
        super().__init__(pai)  # Inicializa o diálogo.
        self.repo = repo  # Guarda repositório.
        self.setWindowTitle("Novo lançamento")  # Título.
        self.setModal(True)  # Bloqueia a janela principal.
        self.setMinimumWidth(400)  # Largura mínima.
        self.descricao = QLineEdit()  # Campo descrição.
        self.valor = QLineEdit()  # Campo monetário.
        self.valor.setPlaceholderText("ex.: 12,50 ou 1.234,50")  # Dica.
        self.data = QDateEdit()  # Campo data com calendário.
        self.data.setCalendarPopup(True)  # Habilita calendário.
        self.data.setDisplayFormat("yyyy-MM-dd")  # Formato AAAA-MM-DD.
        hoje = date.today()  # Data atual.
        inicial = QDate(hoje.year, hoje.month, hoje.day) if (hoje.year, hoje.month) == (ano, mes) else QDate(ano, mes, 1)  # Usa hoje, ou o dia 1 do mês exibido.
        self.data.setDate(inicial)  # Define a data inicial.
        self.tipo = combo_tipo()  # Campo tipo.
        self.categoria = QComboBox()  # Campo categoria.
        self.ajuda = QLabel("Cadastre uma categoria deste tipo antes de registrar.")  # Ajuda.
        self.ajuda.setObjectName("suave")  # Cor secundária.
        self.tipo.currentIndexChanged.connect(self.carregar_opcoes)  # Reage à troca de tipo.
        layout = QVBoxLayout(self)  # Layout principal.
        form = QFormLayout()  # Formulário.
        form.addRow("Descrição", self.descricao)  # Linha.
        form.addRow("Valor (R$)", self.valor)  # Linha.
        form.addRow("Data", self.data)  # Linha.
        form.addRow("Tipo", self.tipo)  # Linha.
        form.addRow("Categoria", self.categoria)  # Linha.
        layout.addLayout(form)  # Adiciona formulário.
        layout.addWidget(self.ajuda)  # Adiciona ajuda.
        rodape = QHBoxLayout()  # Botões.
        rodape.addStretch(1)  # Alinha à direita.
        rodape.addWidget(botao("Cancelar", self.reject))  # Cancelar.
        rodape.addWidget(botao("Salvar", self.salvar, primario=True))  # Salvar.
        layout.addLayout(rodape)  # Adiciona rodapé.
        self.carregar_opcoes()  # Carrega categorias iniciais.
        self.descricao.setFocus()  # Foco inicial.

    def carregar_opcoes(self):  # Atualiza categorias conforme o tipo.
        self.categoria.clear()  # Limpa seleção antiga.
        for item in self.repo.listar_categorias(self.tipo.currentData()):  # Filtra por tipo.
            self.categoria.addItem(item["nome"], item["id"])  # Texto + ID.
        self.ajuda.setVisible(self.categoria.count() == 0)  # Mostra ajuda só se vazio.

    def salvar(self):  # Valida e grava lançamento.
        try:  # Tenta cadastrar.
            if self.categoria.count() == 0:  # Exige categoria.
                raise ValueError("Cadastre e selecione uma categoria do tipo escolhido.")  # Informa ausência.
            self.repo.cadastrar_lancamento(self.descricao.text(), self.valor.text(), self.data.date().toString("yyyy-MM-dd"), self.tipo.currentData(), self.categoria.currentData())  # Salva lançamento.
        except ValueError as erro:  # Trata dados inválidos.
            aviso_erro(self, str(erro))  # Mostra mensagem.
            return  # Mantém o formulário aberto.
        self.accept()  # Fecha formulário.


class JanelaPrincipal(QMainWindow):  # Janela principal do aplicativo.
    def __init__(self, repo=None):  # Aceita repositório injetado (útil em testes).
        super().__init__()  # Inicializa a janela.
        self.repo = repo or Repositorio()  # Cria repositório e inicializa banco.
        hoje = date.today()  # Data atual.
        self.ano, self.mes = hoje.year, hoje.month  # Mês selecionado.
        self.setWindowTitle("Orçamento Pessoal")  # Título da janela.
        self.resize(1100, 760)  # Tamanho inicial.
        self.construir()  # Monta a interface.
        self.atualizar()  # Carrega o mês inicial.

    def construir(self):  # Cria todos os widgets.
        central = QWidget()  # Widget central.
        self.setCentralWidget(central)  # Define como central.
        raiz = QVBoxLayout(central)  # Layout principal.
        raiz.setContentsMargins(22, 22, 22, 12)  # Margens externas.
        raiz.setSpacing(16)  # Espaço entre blocos.

        titulo = QLabel("ORÇAMENTO PESSOAL")  # Título do app.
        titulo.setObjectName("titulo")  # Estilo.
        subtitulo = QLabel("Controle suas receitas e despesas")  # Subtítulo.
        subtitulo.setObjectName("suave")  # Estilo.
        textos = QVBoxLayout()  # Coluna de textos.
        textos.setSpacing(2)  # Espaço curto.
        textos.addWidget(titulo)  # Adiciona título.
        textos.addWidget(subtitulo)  # Adiciona subtítulo.
        cabecalho = QHBoxLayout()  # Linha do cabeçalho.
        cabecalho.addLayout(textos, 1)  # Textos à esquerda.
        cabecalho.addWidget(botao("Categorias", self.abrir_categorias))  # Botão categorias.
        cabecalho.addWidget(botao("＋ Lançamento", self.abrir_lancamento, primario=True))  # Botão novo lançamento.
        raiz.addLayout(cabecalho)  # Adiciona cabeçalho.

        self.titulo_mes = QLabel("")  # Texto do mês.
        self.titulo_mes.setObjectName("mes")  # Estilo.
        self.titulo_mes.setAlignment(Qt.AlignmentFlag.AlignCenter)  # Centraliza.
        navegacao = QHBoxLayout()  # Navegação mensal.
        navegacao.addStretch(1)  # Espaço à esquerda.
        navegacao.addWidget(botao("‹", lambda: self.mudar_mes(-1), nome="navegar"))  # Mês anterior.
        self.titulo_mes.setMinimumWidth(260)  # Evita pular de tamanho.
        navegacao.addWidget(self.titulo_mes)  # Mês atual.
        navegacao.addWidget(botao("›", lambda: self.mudar_mes(1), nome="navegar"))  # Próximo mês.
        navegacao.addStretch(1)  # Espaço à direita.
        raiz.addLayout(navegacao)  # Adiciona navegação.

        self.cartao_receitas = CartaoResumo("RECEITAS")  # Cartão de receitas.
        self.cartao_despesas = CartaoResumo("DESPESAS")  # Cartão de despesas.
        self.cartao_saldo = CartaoResumo("SALDO DO MÊS")  # Cartão de saldo.
        cartoes = QHBoxLayout()  # Linha de cartões.
        cartoes.setSpacing(12)  # Espaço entre cartões.
        for c in (self.cartao_receitas, self.cartao_despesas, self.cartao_saldo):  # Percorre cartões.
            cartoes.addWidget(c, 1)  # Mesma largura.
        raiz.addLayout(cartoes)  # Adiciona cartões.

        self.grafico = GraficoBarras()  # Gráfico por categoria.
        rolagem_grafico = QScrollArea()  # Rolagem se houver muitas categorias.
        rolagem_grafico.setWidgetResizable(True)  # Ajusta largura.
        rolagem_grafico.setWidget(self.grafico)  # Coloca o gráfico.
        rolagem_grafico.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)  # Sem rolagem lateral.
        painel_grafico = self.painel("GASTOS POR CATEGORIA", rolagem_grafico)  # Cartão do gráfico.

        self.tabela = QTableWidget(0, 5)  # Tabela de lançamentos.
        self.tabela.setHorizontalHeaderLabels(["Data", "Descrição", "Categoria", "Valor", ""])  # Cabeçalhos.
        self.tabela.verticalHeader().setVisible(False)  # Sem numeração de linhas.
        self.tabela.verticalHeader().setDefaultSectionSize(40)  # Altura das linhas.
        self.tabela.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)  # Somente leitura.
        self.tabela.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)  # Sem seleção.
        self.tabela.setShowGrid(False)  # Sem grade.
        cab = self.tabela.horizontalHeader()  # Cabeçalho horizontal.
        cab.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)  # Data.
        cab.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # Descrição.
        cab.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)  # Categoria.
        cab.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)  # Valor.
        cab.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)  # Botão remover.
        self.vazio = QLabel("Nenhum lançamento neste mês.")  # Mensagem de lista vazia.
        self.vazio.setObjectName("suave")  # Estilo.
        painel_lista = self.painel("LANÇAMENTOS DO MÊS", self.tabela, self.vazio)  # Cartão da lista.

        corpo = QHBoxLayout()  # Gráfico à esquerda, lista à direita.
        corpo.setSpacing(12)  # Espaço entre painéis.
        corpo.addWidget(painel_grafico, 4)  # Proporção do gráfico.
        corpo.addWidget(painel_lista, 6)  # Proporção da lista.
        raiz.addLayout(corpo, 1)  # Ocupa o espaço restante.
        self.statusBar().setSizeGripEnabled(False)  # Barra de status simples.

    def painel(self, titulo, *widgets):  # Monta um cartão com título e conteúdo.
        quadro = QFrame()  # Quadro do cartão.
        quadro.setObjectName("cartao")  # Estilo de cartão.
        layout = QVBoxLayout(quadro)  # Layout interno.
        layout.setContentsMargins(18, 16, 18, 16)  # Margens internas.
        rotulo = QLabel(titulo)  # Título da seção.
        rotulo.setObjectName("secao")  # Estilo.
        layout.addWidget(rotulo)  # Adiciona título.
        for w in widgets:  # Adiciona conteúdo.
            layout.addWidget(w, 1 if isinstance(w, (QTableWidget, QScrollArea)) else 0)  # Tabela/rolagem esticam.
        return quadro  # Devolve o cartão.

    def atualizar(self):  # Atualiza painel, gráfico e lista do mês.
        resumo = self.repo.resumo_mes(self.ano, self.mes)  # Busca totais.
        lancamentos = self.repo.listar_lancamentos(self.ano, self.mes)  # Busca lançamentos.
        gastos = self.repo.gastos_por_categoria(self.ano, self.mes)  # Busca gastos por categoria.
        self.titulo_mes.setText(f"{NOMES_MESES[self.mes - 1]} de {self.ano}")  # Atualiza mês.
        self.cartao_receitas.definir(formatar_dinheiro(resumo["receitas"]), COR_VERDE)  # Mostra receitas.
        self.cartao_despesas.definir(formatar_dinheiro(resumo["despesas"]), COR_VERMELHO)  # Mostra despesas.
        self.cartao_saldo.definir(formatar_dinheiro(resumo["saldo"]), COR_VERMELHO if resumo["saldo"] < 0 else COR_VERDE)  # Destaca saldo negativo.
        self.grafico.definir_dados(gastos)  # Atualiza gráfico.
        self.vazio.setVisible(not lancamentos)  # Mensagem quando não há lançamentos.
        self.tabela.setVisible(bool(lancamentos))  # Esconde tabela vazia.
        self.tabela.setRowCount(len(lancamentos))  # Ajusta linhas.
        for linha, item in enumerate(lancamentos):  # Percorre lançamentos.
            receita = item["tipo"] == "receita"  # Define tipo.
            cor = QBrush(QColor(COR_VERDE if receita else COR_VERMELHO))  # Cor por tipo.
            valor = QTableWidgetItem(f"{'+' if receita else '-'}{formatar_dinheiro(item['valor_centavos'])}")  # Valor com sinal.
            valor.setForeground(cor)  # Colore valor.
            valor.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)  # Alinha à direita.
            self.tabela.setItem(linha, 0, QTableWidgetItem(item["data"]))  # Data.
            self.tabela.setItem(linha, 1, QTableWidgetItem(item["descricao"]))  # Descrição.
            self.tabela.setItem(linha, 2, QTableWidgetItem(item["categoria_nome"]))  # Categoria.
            self.tabela.setItem(linha, 3, valor)  # Valor.
            self.tabela.setCellWidget(linha, 4, botao("Remover", lambda i=item["id"]: self.remover_lancamento(i), nome="perigo"))  # Botão remover.

    def mudar_mes(self, delta):  # Navega entre meses inclusive virada do ano.
        total = self.ano * 12 + self.mes - 1 + delta  # Converte ano e mês em índice.
        self.ano, mes_zero = divmod(total, 12)  # Recupera ano e mês base zero.
        self.mes = mes_zero + 1  # Ajusta mês para um até doze.
        self.atualizar()  # Atualiza conteúdo.

    def remover_lancamento(self, lancamento_id):  # Remove lançamento escolhido (com confirmação).
        caixa = QMessageBox(self)  # Caixa de confirmação.
        caixa.setIcon(QMessageBox.Icon.Question)  # Ícone.
        caixa.setWindowTitle("Remover lançamento")  # Título.
        caixa.setText("Deseja remover este lançamento?")  # Pergunta.
        sim = caixa.addButton("Remover", QMessageBox.ButtonRole.DestructiveRole)  # Botão de confirmar.
        caixa.addButton("Cancelar", QMessageBox.ButtonRole.RejectRole)  # Botão de cancelar.
        caixa.exec()  # Exibe.
        if caixa.clickedButton() is not sim:  # Usuário desistiu.
            return  # Nada a fazer.
        self.repo.excluir_lancamento(lancamento_id)  # Exclui no banco.
        self.statusBar().showMessage("Lançamento removido.", 4000)  # Confirma.
        self.atualizar()  # Atualiza lista e totais.

    def abrir_categorias(self):  # Abre diálogo de cadastro de categorias.
        DialogoCategorias(self.repo, self).exec()  # Exibe e aguarda.

    def abrir_lancamento(self):  # Abre formulário de novo lançamento.
        dialogo = DialogoLancamento(self.repo, self.ano, self.mes, self)  # Cria formulário.
        if dialogo.exec() == QDialog.DialogCode.Accepted:  # Salvou com sucesso.
            self.statusBar().showMessage("Lançamento cadastrado.", 4000)  # Confirma.
            data = dialogo.data.date()  # Data do lançamento criado.
            self.ano, self.mes = data.year(), data.month()  # Vai para o mês do novo lançamento (ele não "some").
            self.atualizar()  # Atualiza painel.
