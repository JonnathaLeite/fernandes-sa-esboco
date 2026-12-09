"""Advogados do escritório (página Profissionais).

`sociedade` aponta para a chave de SOCIEDADES em ferramentas/config.py.
`apresentacao` é o parágrafo de abertura; `formacao` vira uma lista abaixo dele.
Com os dois vazios, o site mostra um aviso de texto pendente.
"""

PROFISSIONAIS = [
    {
        "slug": "lucas-fernandes",
        "nome": "Lucas Fernandes",
        "oab": "OAB/RO 11772",
        "area": "Direito Previdenciário e Seguridade Social",
        "foto": "equipe/lucas.webp",
        "sociedade": "lucas",
        "apresentacao": "Atua no Direito Previdenciário há 10 anos.",
        "formacao": [
            "MBA em Advocacia Estratégica do Agronegócio pela Faculdade de Direito de Campinas (Unità), em andamento.",
            "Pós-graduação em Direito Previdenciário e Processo do Trabalho pela Pontifícia Universidade Católica "
            "de São Paulo (PUC-SP), em andamento.",
        ],
    },
    {
        "slug": "matheus-sa",
        "nome": "Matheus Sá",
        "oab": "OAB/RO 15992",
        "area": "Direito Previdenciário e Seguridade Social",
        "foto": "equipe/matheus.webp",
        "sociedade": "matheus",
        "apresentacao": "Atua no Direito Previdenciário há 10 anos.",
        "formacao": [
            "MBA em Advocacia Estratégica do Agronegócio pela Faculdade de Direito de Campinas (Unità), em andamento.",
            "Pós-graduação em Direito Previdenciário e Processo do Trabalho pela Pontifícia Universidade Católica "
            "de São Paulo (PUC-SP), em andamento.",
        ],
    },
]
