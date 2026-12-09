"""Textos das páginas que o escritório pode trocar sem mexer no layout.

No site estático eles entram como estão aqui. No WordPress viram campos em
Aparência > Personalizar, já preenchidos com estes mesmos textos.

Cada entrada: chave -> (seção do painel, rótulo do campo, texto padrão).
Textos com várias linhas viram lista (um item por linha).
"""

SECOES = {
    "inicio": "Textos da página inicial",
    "paginas": "Textos das outras páginas",
}

TEXTOS = {
    "inicio_sobretitulo": ("inicio", "Banner: linha acima do título", "Direito Previdenciário · Ji-Paraná,\u00a0RO"),
    "inicio_titulo": ("inicio", "Banner: título", "Seus direitos previdenciários, analisados com cuidado"),
    "inicio_chamada": (
        "inicio",
        "Banner: texto abaixo do título",
        "Aposentadorias, BPC/LOAS, benefícios por incapacidade, pensões e recursos ao INSS, com "
        "atendimento próximo do primeiro contato até a decisão final.",
    ),
    "inicio_servicos": (
        "inicio",
        "Serviços: texto ao lado do título",
        "Atuamos para segurados urbanos e rurais, do pedido no INSS ao recurso administrativo ou à ação "
        "na Justiça, quando necessária.",
    ),
    "etapa1_titulo": ("inicio", "Como trabalhamos: etapa 1 (título)", "Você conta sua história"),
    "etapa1_texto": (
        "inicio",
        "Como trabalhamos: etapa 1 (texto)",
        "Ouvimos você e olhamos seus documentos com calma.",
    ),
    "etapa2_titulo": ("inicio", "Como trabalhamos: etapa 2 (título)", "Mostramos o caminho"),
    "etapa2_texto": (
        "inicio",
        "Como trabalhamos: etapa 2 (texto)",
        "Explicamos, sem juridiquês, o que pode ser feito no seu caso.",
    ),
    "etapa3_titulo": ("inicio", "Como trabalhamos: etapa 3 (título)", "Cuidamos de tudo"),
    "etapa3_texto": (
        "inicio",
        "Como trabalhamos: etapa 3 (texto)",
        "Acompanhamos os prazos e o INSS, e avisamos você a cada passo.",
    ),
    "duvidas_titulo": ("inicio", "Dúvidas em vídeo: título", "Respostas em menos de um minuto"),
    "duvidas_texto": (
        "inicio",
        "Dúvidas em vídeo: texto",
        "As perguntas que mais chegam ao escritório, explicadas em vídeos curtos e com resumo escrito.",
    ),
    "instagram_texto": (
        "inicio",
        "Instagram: texto",
        "Acompanhe dicas sobre benefícios, prazos e novidades do INSS no nosso perfil.",
    ),
    "servicos_chamada": (
        "paginas",
        "Serviços: texto do quadro final",
        "Cada caso depende do histórico de contribuições e dos documentos disponíveis. Fale com o "
        "escritório para agendar um atendimento.",
    ),
    "profissionais_chamada": (
        "paginas",
        "Profissionais: texto do quadro final",
        "Quer conversar com um dos nossos advogados? Agende um atendimento presencial ou pelo WhatsApp.",
    ),
    "contato_documentos": (
        "paginas",
        "Contato: o que trazer no primeiro atendimento (um item por linha)",
        "Documento oficial com foto e CPF\n"
        "Comprovante de endereço\n"
        "Carteiras de trabalho e carnês de contribuição, se houver\n"
        "Cartas e decisões recebidas do INSS",
    ),
}

# Fotos do banner da página inicial (pasta assets/img/), na ordem em que aparecem:
# equipe → marca → ambiente → detalhes. O segundo valor é o ponto da foto que
# fica centralizado no celular, onde só cabe uma faixa vertical da imagem.
FOTOS_DO_BANNER = [
    ("banner-equipe.webp", "77%"),
    ("banner-marca.webp", "62%"),
    ("banner-mesa.webp", "40%"),
    ("banner-estojo.webp", "58%"),
    ("banner-cartao.webp", "45%"),
    ("banner-mesa-de-cima.webp", "60%"),
]
