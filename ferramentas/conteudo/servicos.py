"""Serviços do escritório.

Este arquivo alimenta os cards da Home e a página `servicos.html`.
Textos curtos e em linguagem simples: quem lê não precisa conhecer termos jurídicos.
O campo `video` aponta para uma pergunta de `ferramentas/videos/perguntas.py`.
"""

SERVICOS = [
    {
        "slug": "aposentadorias",
        "nome": "Aposentadorias",
        "resumo": "Descobrimos qual regra de aposentadoria é a mais vantajosa para você.",
        "para_quem": [
            "Por idade",
            "Por tempo de contribuição",
            "Rural",
            "Especial (trabalho insalubre)",
            "Pessoa com deficiência",
        ],
        "como_ajudamos": "Conferimos seu histórico e reunimos as provas que faltam.",
        "video": "tempo-de-contribuicao",
    },
    {
        "slug": "bpc-loas",
        "nome": "BPC/LOAS",
        "resumo": (
            "Um salário mínimo por mês para idosos e pessoas com deficiência de baixa renda, "
            "mesmo sem nunca ter contribuído."
        ),
        "para_quem": ["Idosos a partir de 65 anos", "Pessoas com deficiência", "Quem teve o pedido negado"],
        "como_ajudamos": "Cuidamos do pedido, do CadÚnico e da avaliação.",
        "video": "bpc",
    },
    {
        "slug": "incapacidade",
        "nome": "Benefícios por incapacidade",
        "resumo": "Para quem não pode trabalhar por causa de uma doença ou de um acidente.",
        "para_quem": [
            "Auxílio-doença",
            "Aposentadoria por invalidez",
            "Auxílio-acidente",
            "Convocados no pente-fino",
        ],
        "como_ajudamos": "Organizamos os laudos e preparamos você para a perícia.",
        "video": "doencas-incapacidade",
    },
    {
        "slug": "pensao",
        "nome": "Pensão por morte",
        "resumo": "Benefício para a família de quem contribuía para o INSS e faleceu.",
        "para_quem": [
            "Marido, esposa ou companheiro(a)",
            "Filhos menores de 21 anos",
            "Pais que dependiam de quem faleceu",
        ],
        "como_ajudamos": "Reunimos os documentos e acompanhamos o pedido.",
        "video": "acumular-beneficios",
    },
    {
        "slug": "revisoes",
        "nome": "Revisões e planejamento",
        "resumo": "Para quem acha que recebe menos do que deveria ou quer planejar a aposentadoria.",
        "para_quem": [
            "Benefício com valor errado",
            "Contribuições faltando",
            "Quem vai se aposentar em breve",
        ],
        "como_ajudamos": "Conferimos tudo e corrigimos o que estiver errado.",
        "video": "conferir-cnis",
    },
    {
        "slug": "recursos",
        "nome": "Recursos e ações judiciais",
        "resumo": "O INSS negou? Ainda dá para recorrer ou levar o caso à Justiça.",
        "para_quem": ["Pedido negado", "Benefício cortado", "Demora na resposta do INSS"],
        "como_ajudamos": "Analisamos o motivo e recorremos dentro do prazo.",
        "video": "pedido-negado",
    },
]
