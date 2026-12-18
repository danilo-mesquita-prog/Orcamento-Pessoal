"""Ponto de entrada do aplicativo Orçamento Pessoal (PySide6)."""

import sys  # Argumentos e código de saída.

from PySide6.QtWidgets import QApplication  # Aplicação Qt.

from tema import ESTILO  # Estilo escuro (QSS).
from telas.principal import JanelaPrincipal  # Janela principal.


def main():  # Inicia a aplicação desktop.
    app = QApplication(sys.argv)  # Cria a aplicação.
    app.setStyleSheet(ESTILO)  # Aplica o tema escuro a todas as janelas.
    janela = JanelaPrincipal()  # Cria a janela (e o banco, se preciso).
    janela.show()  # Exibe a janela.
    sys.exit(app.exec())  # Loop de eventos.


if __name__ == "__main__":  # Executa quando o arquivo é iniciado diretamente.
    main()  # Inicia.
