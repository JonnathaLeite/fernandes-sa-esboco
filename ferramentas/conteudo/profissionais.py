"""Advogados do escritório (página Profissionais).

`cargo` aparece acima do nome. `sociedade` (opcional) aponta para a chave de
SOCIEDADES em ferramentas/config.py; `area` também é opcional.
`apresentacao` é o parágrafo de abertura; `formacao` vira uma lista abaixo dele.
Com os dois vazios, o site mostra um aviso de texto pendente.
"""

PROFISSIONAIS = [
    {
        "slug": "lucas-fernandes",
        "nome": "Lucas Fernandes",
        "cargo": "Advogado · OAB/RO 11772",
        "area": "Direito Previdenciário e Seguridade Social",
        "foto": "equipe/lucas.webp",
        "sociedade": "lucas",
        "apresentacao": "Experiência no Direito Previdenciário há 10 anos.",
        "formacao": [
            "Graduação em Direito pela Universidade São Lucas.",
            "MBA em Advocacia Estratégica do Agronegócio pela Faculdade de Direito de Campinas (Unità), em andamento.",
            "Pós-graduação em Direito Previdenciário e Processo do Trabalho pela Pontifícia Universidade Católica "
            "de São Paulo (PUC-SP), em andamento.",
        ],
    },
    {
        "slug": "matheus-sa",
        "nome": "Matheus Sá",
        "cargo": "Advogado · OAB/RO 15992",
        "area": "Direito Previdenciário e Seguridade Social",
        "foto": "equipe/matheus.webp",
        "sociedade": "matheus",
        "apresentacao": "Experiência no Direito Previdenciário há 10 anos.",
        "formacao": [
            "Graduação em Direito pela Universidade São Lucas.",
            "MBA em Advocacia Estratégica do Agronegócio pela Faculdade de Direito de Campinas (Unità), em andamento.",
            "Pós-graduação em Direito Previdenciário e Processo do Trabalho pela Pontifícia Universidade Católica "
            "de São Paulo (PUC-SP), em andamento.",
        ],
    },
    {
        "slug": "elizama-nascimento",
        "nome": "Elizama Souza Nascimento",
        "cargo": "Administradora",
        "area": "",
        "foto": "equipe/elizama.webp",
        "sociedade": "",
        "apresentacao": "",
        "formacao": [
            "Administração pela Universidade Federal de Rondônia (UNIR).",
            "Direito pelo Centro Universitário Estácio de Ji-Paraná, em formação.",
        ],
    },
    {
        "slug": "tainara-iarema",
        "nome": "Tainara Coimbra Iarema",
        "cargo": "Estagiária de Direito",
        "area": "",
        "foto": "equipe/tainara.webp",
        "sociedade": "",
        "apresentacao": "",
        "formacao": [],
    },
]
