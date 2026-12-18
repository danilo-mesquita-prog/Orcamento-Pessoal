"""Modelos de dados usados pelo aplicativo de orçamento pessoal."""

from dataclasses import dataclass  # Importa o recurso para criar classes de dados.


@dataclass
class Categoria:  # Representa uma categoria cadastrada.
    id: int  # Identificador único no banco.
    nome: str  # Nome informado pelo usuário.
    tipo: str  # Tipo da categoria: receita ou despesa.


@dataclass
class Lancamento:  # Representa uma receita ou despesa.
    id: int  # Identificador único no banco.
    descricao: str  # Descrição do lançamento.
    valor_centavos: int  # Valor em centavos, sem usar float.
    data: str  # Data no formato AAAA-MM-DD.
    tipo: str  # Tipo: receita ou despesa.
    categoria_id: int  # Identificador da categoria relacionada.
    categoria_nome: str = ""  # Nome da categoria para exibição.
