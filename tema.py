"""Cores e estilos (QSS) compartilhados pelo aplicativo."""

COR_FUNDO = "#08111F"  # Fundo azul-marinho.
COR_CARTAO = "#151F32"  # Fundo dos cartões.
COR_CAMPO = "#0E1829"  # Fundo dos campos de entrada.
COR_BORDA = "#2A3A50"  # Linhas e bordas.
COR_CIANO = "#08C7E5"  # Cor principal.
COR_TEXTO = "#E8F3FC"  # Texto claro.
COR_TEXTO_SUAVE = "#A9BDD0"  # Texto secundário.
COR_VERDE = "#45D483"  # Cor para receitas.
COR_VERMELHO = "#F06B70"  # Cor para despesas e saldo negativo.

ESTILO = f"""
QWidget {{ background-color: {COR_FUNDO}; color: {COR_TEXTO}; font-size: 14px; }}
QLabel {{ background: transparent; }}
QFrame#cartao {{ background-color: {COR_CARTAO}; border-radius: 12px; }}
QLabel#titulo {{ color: {COR_CIANO}; font-size: 28px; font-weight: bold; }}
QLabel#secao {{ color: {COR_CIANO}; font-size: 16px; font-weight: bold; }}
QLabel#suave {{ color: {COR_TEXTO_SUAVE}; }}
QLabel#mes {{ font-size: 22px; font-weight: bold; }}
QLineEdit, QComboBox, QDateEdit {{ background-color: {COR_CAMPO}; border: 1px solid {COR_BORDA}; border-radius: 6px; padding: 6px 8px; }}
QLineEdit:focus, QComboBox:focus, QDateEdit:focus {{ border: 1px solid {COR_CIANO}; }}
QComboBox QAbstractItemView {{ background-color: {COR_CARTAO}; selection-background-color: {COR_CIANO}; selection-color: #061321; }}
QPushButton {{ background-color: #1E2C44; border: none; border-radius: 6px; padding: 8px 14px; }}
QPushButton:hover {{ background-color: #28395A; }}
QPushButton#primario {{ background-color: {COR_CIANO}; color: #061321; font-weight: bold; }}
QPushButton#primario:hover {{ background-color: #3BD8F2; }}
QPushButton#perigo {{ color: {COR_VERMELHO}; }}
QPushButton#navegar {{ font-size: 18px; padding: 4px 12px; }}
QTableWidget {{ background-color: transparent; border: none; gridline-color: {COR_BORDA}; }}
QTableWidget::item {{ border-bottom: 1px solid {COR_BORDA}; padding: 4px; }}
QHeaderView::section {{ background-color: transparent; color: {COR_TEXTO_SUAVE}; border: none; border-bottom: 1px solid {COR_BORDA}; padding: 6px; font-weight: bold; }}
QListWidget {{ background-color: {COR_CAMPO}; border: 1px solid {COR_BORDA}; border-radius: 6px; }}
QListWidget::item {{ padding: 6px; }}
QListWidget::item:selected {{ background-color: {COR_CIANO}; color: #061321; }}
QScrollArea {{ background: transparent; border: none; }}
QScrollArea > QWidget > QWidget {{ background: transparent; }}
QScrollBar:vertical {{ background: transparent; width: 10px; }}
QScrollBar::handle:vertical {{ background: {COR_BORDA}; border-radius: 5px; min-height: 24px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QStatusBar {{ background: transparent; color: {COR_CIANO}; }}
"""
