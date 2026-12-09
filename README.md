# Fernandes & Sá Advocacia

Site institucional do escritório Fernandes & Sá Advocacia (Direito Previdenciário, Ji-Paraná/RO).

O site publicado é estático: HTML, CSS e JavaScript puro, sem framework e sem dependências em produção. As páginas são montadas por um gerador em Python (só biblioteca padrão) a partir da pasta `fonte/`, e o mesmo conteúdo também sai como **tema WordPress**.

Prévia: <https://jonnathaleite.github.io/fernandes-sa-esboco/>

## Estrutura

```
.
├── fonte/                      ← conteúdo e layout (edite aqui)
│   ├── partes/                 base, cabeçalho, rodapé, capa, mapa, ícones SVG
│   ├── paginas/                Home, Serviços, Profissionais, Dúvidas, Blog, Contato, políticas
│   ├── blog/                   artigos (um arquivo por artigo)
│   └── wordpress/              modelos PHP do tema (functions.php, header.php, single.php…)
├── ferramentas/
│   ├── config.py               dados do escritório, menu, caminhos e leitura do .env
│   ├── graficos.py             funções de desenho comuns (capas e vídeos)
│   ├── conteudo/               textos dos serviços e das perguntas frequentes
│   ├── site/                   gerador do site estático (construir, componentes, destinos, capas)
│   ├── videos/gerar.py         vídeos das dúvidas frequentes (Pillow + FFmpeg)
│   ├── wordpress/              gerador do tema e exportação dos artigos (WXR)
│   └── empacotar.py            gera os pacotes de publicação em dist/
├── assets/                     CSS, JS, imagens, fontes e vídeos (usados pelo site e pelo tema)
├── testes/                     pytest: páginas geradas, tema WordPress e navegador (Playwright)
├── index.html, servicos/, blog/…  páginas geradas, uma pasta por página (não edite à mão)
├── .env.example                variáveis de ambiente
├── pyproject.toml              configuração do Ruff e do pytest
├── requirements-dev.txt        dependências de desenvolvimento
└── package.json                Prettier
```

As páginas geradas ficam versionadas porque o GitHub Pages publica a raiz da branch `main`. Cada página é uma pasta com `index.html`, para os endereços saírem limpos (`/servicos/`, `/blog/nome-do-artigo/`), sem `.html`.

## Pré-requisitos

- Python 3.10 ou mais recente
- Node.js 18 ou mais recente (só para o Prettier)
- FFmpeg (só para gerar os vídeos)
- PHP 7.4 ou mais recente (opcional, para o teste de sintaxe do tema)

## Instalação

```sh
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python -m playwright install chromium
npm install
cp .env.example .env               # ajuste SITE_URL e HOSPEDAGEM
```

## Comandos

| Tarefa                                 | Comando                                                      |
| -------------------------------------- | ------------------------------------------------------------ |
| Montar o site na raiz                  | `python -m ferramentas.site.construir`                       |
| Montar em outra pasta                  | `python -m ferramentas.site.construir --saida /tmp/site`     |
| Ver localmente                         | `python -m http.server 8000` e abrir <http://localhost:8000> |
| Gerar capas dos artigos                | `python -m ferramentas.site.capas`                           |
| Gerar vídeos das dúvidas               | `python -m ferramentas.videos.gerar`                         |
| Gerar um vídeo só                      | `python -m ferramentas.videos.gerar --apenas bpc`            |
| Gerar o tema WordPress                 | `python -m ferramentas.wordpress.tema`                       |
| Exportar artigos para o WordPress      | `python -m ferramentas.wordpress.artigos`                    |
| Gerar todos os pacotes de publicação   | `python -m ferramentas.empacotar`                            |
| Testes                                 | `pytest`                                                     |
| Testes sem navegador                   | `pytest -m "not navegador"`                                  |
| Lint e formatação do Python            | `ruff check .` e `ruff format .`                             |
| Formatação de HTML, CSS, JS e Markdown | `npm run format`                                             |

Ordem ao editar: altere `fonte/` (ou `ferramentas/conteudo/`), rode `npm run format`, depois `python -m ferramentas.site.construir` e `npm run format` de novo (para formatar as páginas geradas), e por fim `pytest`. O teste `test_saida_na_raiz_esta_atualizada` acusa quando as páginas da raiz ficaram desatualizadas.

## Como o gerador funciona

Cada arquivo de `fonte/paginas/` e `fonte/blog/` começa com um bloco de metadados:

```html
<!--
titulo: Nossos serviços
descricao: Texto usado no Google e no compartilhamento.
menu: servicos
capa: documentos.webp
-->
```

O restante é HTML com marcadores `{{ nome }}`. Os valores vêm de `ferramentas/config.py` (telefone, endereço, links) e dos componentes em `ferramentas/site/componentes.py`. Marcador sem valor interrompe a geração, para não publicar página quebrada.

Os links são resolvidos por um "destino" (`ferramentas/site/destinos.py`): no site estático viram `servicos/`; no tema WordPress viram `home_url( '/servicos/' )`. É assim que um único conteúdo gera os dois formatos.

## Onde mudar o quê

| O que mudar                         | Onde                                            |
| ----------------------------------- | ----------------------------------------------- |
| Telefone, e-mail, endereço, horário | `Escritorio` em `ferramentas/config.py`         |
| Menu                                | `MENU` em `ferramentas/config.py`               |
| Serviços                            | `ferramentas/conteudo/servicos.py`              |
| Perguntas e vídeos                  | `ferramentas/conteudo/perguntas.py`             |
| Cabeçalho e rodapé                  | `fonte/partes/cabecalho.html` e `rodape.html`   |
| Cores, fontes e espaçamentos        | variáveis no início de `assets/css/estilo.css`  |
| Aberto/fechado e tema do mapa       | constantes no início de `assets/js/horario.js`  |
| Banner da Home                      | bloco `data-capa` em `fonte/paginas/index.html` |
| Fotos dos advogados                 | `assets/img/equipe/` (proporção 4:5)            |

### Novo artigo

1. Copie um arquivo de `fonte/blog/` e ajuste os metadados (`titulo`, `resumo`, `titulo_capa`, `tema`, `data`, `autor`, `leitura`, `foto`). O nome do arquivo vira o endereço.
2. Rode `python -m ferramentas.site.capas` e `python -m ferramentas.site.construir`.

No WordPress, artigos novos são escritos direto no painel (Posts > Adicionar novo), com imagem destacada de 1200 × 675.

## Publicação na Hostinger

Antes de empacotar, ajuste o `.env`:

```sh
SITE_URL=https://www.dominio-do-escritorio.com.br/
HOSPEDAGEM=Hostinger (Hostinger International Ltd.)
```

Depois rode `python -m ferramentas.empacotar`. Os arquivos ficam em `dist/`.

### Opção A: site estático (mais simples e mais rápido)

1. No hPanel, em **Sites**, crie o site para o domínio (sem WordPress).
2. Em **Arquivos > Gerenciador de arquivos**, abra `public_html`, envie `dist/site-estatico.zip` e use **Extrair**. O `index.html` precisa ficar direto em `public_html`.
3. Em **Segurança > SSL**, ative o certificado gratuito e a opção de forçar HTTPS.
4. Teste todas as páginas e o botão do WhatsApp.

Para atualizar, repita o passo 2 com o zip novo.

### Opção B: WordPress (para editar pelo painel)

1. No hPanel, instale o WordPress pelo **Auto Installer**, em português do Brasil.
2. Em **Aparência > Temas > Adicionar novo > Enviar tema**, envie `dist/tema-wordpress.zip` e ative. Na ativação o tema cria as páginas (Início, Serviços, Profissionais, Dúvidas, Blog, Contato e políticas), define a página inicial e a de posts e ativa links amigáveis (`/servicos/`).
3. Em **Ferramentas > Importar > WordPress**, instale o importador e envie `dist/artigos-iniciais.xml` para trazer os artigos atuais.
4. Em **Configurações > Geral**, confira o título do site e o fuso horário (Porto Velho).
   Em **Usuários > Perfil**, preencha o "Nome para exibição" (ex.: Equipe Fernandes & Sá): é o autor mostrado nos artigos.
5. Plugins recomendados:
   - **Rank Math SEO** ou **Yoast SEO**: título e descrição de cada página, sitemap e Google Search Console.
   - **Complianz** ou **CookieYes**: banner de consentimento de cookies (LGPD), principalmente se for adicionado Google Analytics ou Pixel da Meta.
   - **LiteSpeed Cache**: já vem na Hostinger; deixe ativo.
   - **Wordfence** ou o scanner de segurança da própria Hostinger.
6. Ative o SSL, como na opção A.

O layout das páginas institucionais fica nos arquivos do tema. Para mudar textos dessas páginas, edite `fonte/`, gere o tema de novo e envie a nova versão (o WordPress pergunta se deve substituir o tema atual). Os artigos do blog são editados só pelo painel.

## Padrões do projeto

- Formatação: Prettier (HTML, CSS, JS, Markdown), Ruff (Python) e EditorConfig. O VS Code aplica tudo ao salvar com as extensões recomendadas em `.vscode/`.
- CI: o GitHub Actions roda lint e testes a cada push (`.github/workflows/verificar.yml`).
- Nenhum serviço de terceiros carregado por padrão, exceto o mapa do Google na página de contato.
- Acessibilidade: navegação por teclado, foco visível, textos alternativos e `prefers-reduced-motion`.
- Publicidade dentro das regras da OAB (Provimento nº 205/2021): conteúdo informativo, sem promessa de resultado.

## Pendências do cliente

- [ ] Nome e contato do encarregado de dados (LGPD).
- [ ] Apresentação profissional e fotos oficiais dos advogados.
- [ ] Domínio definitivo.
- [ ] Revisão jurídica das políticas, das respostas em vídeo e dos artigos.

---

Desenvolvido por [JL Inovações Tecnológicas](https://jlinovatec.com.br/).
