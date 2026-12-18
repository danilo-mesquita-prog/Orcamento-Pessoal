"""Componentes reutilizáveis da interface PySide6."""

from PySide6.QtCore import Qt, QRectF  # Alinhamentos e retângulos.
from PySide6.QtGui import QColor, QPainter  # Desenho do gráfico.
from PySide6.QtWidgets import QFrame, QLabel, QPushButton, QVBoxLayout, QWidget  # Widgets base.

from repositorio import formatar_dinheiro  # Formata os valores do gráfico.
from tema import COR_CIANO, COR_TEXTO, COR_TEXTO_SUAVE  # Cores do tema.


def botao(texto, acao, primario=False, nome=None):  # Cria botão padrão do aplicativo.
    b = QPushButton(texto)  # Cria o botão.
    b.setCursor(Qt.CursorShape.PointingHandCursor)  # Mostra a mãozinha ao passar o mouse.
    if primario:  # Botão de destaque.
        b.setObjectName("primario")  # Aplica estilo QSS.
    elif nome:  # Estilo opcional (perigo, navegar...).
        b.setObjectName(nome)  # Aplica estilo QSS.
    b.clicked.connect(lambda _checked=False: acao())  # Ignora o argumento "checked" do Qt.
    return b  # Devolve o botão.


class CartaoResumo(QFrame):  # Cartão com título pequeno e valor grande.
    def __init__(self, titulo):  # Recebe o rótulo do cartão.
        super().__init__()  # Inicializa o QFrame.
        self.setObjectName("cartao")  # Aplica estilo de cartão.
        layout = QVBoxLayout(self)  # Layout vertical.
        layout.setContentsMargins(18, 14, 18, 14)  # Margens internas.
        rotulo = QLabel(titulo)  # Título do cartão.
        rotulo.setObjectName("suave")  # Cor secundária.
        self.valor = QLabel("")  # Valor exibido.
        self.valor.setStyleSheet("font-size: 22px; font-weight: bold;")  # Destaque do valor.
        layout.addWidget(rotulo)  # Adiciona título.
        layout.addWidget(self.valor)  # Adiciona valor.

    def definir(self, texto, cor):  # Atualiza texto e cor do valor.
        self.valor.setText(texto)  # Define o texto.
        self.valor.setStyleSheet(f"font-size: 22px; font-weight: bold; color: {cor};")  # Define a cor.


class GraficoBarras(QWidget):  # Gráfico de barras horizontais desenhado com QPainter.
    ALTURA_LINHA = 32  # Altura de cada categoria.
    LARGURA_NOME = 120  # Espaço do nome da categoria.
    LARGURA_VALOR = 110  # Espaço do valor.

    def __init__(self):  # Cria o gráfico vazio.
        super().__init__()  # Inicializa o QWidget.
        self.dados = []  # Lista de {"nome", "total"}.
        self.setMinimumHeight(self.ALTURA_LINHA)  # Altura mínima.

    def definir_dados(self, dados):  # Atualiza os dados e redesenha.
        self.dados = list(dados)  # Guarda cópia.
        self.setMinimumHeight(max(1, len(self.dados)) * self.ALTURA_LINHA)  # Cresce conforme as categorias.
        self.update()  # Pede repintura.

    def paintEvent(self, evento):  # Desenha as barras.
        p = QPainter(self)  # Pintor do widget.
        p.setRenderHint(QPainter.RenderHint.Antialiasing)  # Bordas suaves.
        alinh_v = Qt.AlignmentFlag.AlignVCenter  # Centraliza verticalmente.
        if not self.dados:  # Sem despesas.
            p.setPen(QColor(COR_TEXTO_SUAVE))  # Cor suave.
            p.drawText(QRectF(0, 0, self.width(), self.ALTURA_LINHA), Qt.AlignmentFlag.AlignLeft | alinh_v, "Ainda não há despesas neste mês.")  # Mensagem.
            p.end()  # Finaliza.
            return  # Nada mais a desenhar.
        maior = max(item["total"] for item in self.dados) or 1  # Maior valor.
        area = max(40, self.width() - self.LARGURA_NOME - self.LARGURA_VALOR - 24)  # Largura disponível das barras.
        x_barra = self.LARGURA_NOME + 8  # Início das barras.
        x_valor = x_barra + area + 8  # Início do valor.
        metricas = p.fontMetrics()  # Para cortar nomes longos.
        for i, item in enumerate(self.dados):  # Percorre categorias já ordenadas.
            y = i * self.ALTURA_LINHA  # Topo da linha.
            nome = metricas.elidedText(item["nome"], Qt.TextElideMode.ElideRight, self.LARGURA_NOME)  # Corta com reticências.
            p.setPen(QColor(COR_TEXTO))  # Cor do texto.
            p.drawText(QRectF(0, y, self.LARGURA_NOME, self.ALTURA_LINHA), Qt.AlignmentFlag.AlignLeft | alinh_v, nome)  # Nome.
            largura = max(8.0, area * item["total"] / maior)  # Largura proporcional.
            p.setPen(Qt.PenStyle.NoPen)  # Barra sem contorno.
            p.setBrush(QColor(COR_CIANO))  # Cor da barra.
            p.drawRoundedRect(QRectF(x_barra, y + 7, largura, self.ALTURA_LINHA - 14), 5, 5)  # Barra.
            p.setPen(QColor(COR_TEXTO))  # Cor do valor.
            p.drawText(QRectF(x_valor, y, self.LARGURA_VALOR, self.ALTURA_LINHA), Qt.AlignmentFlag.AlignRight | alinh_v, formatar_dinheiro(item["total"]))  # Valor.
        p.end()  # Finaliza o desenho.
