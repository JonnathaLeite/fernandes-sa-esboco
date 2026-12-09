// Central de dúvidas em vídeo.
// Computador: lista à esquerda e vídeo à direita. Celular: o vídeo abre dentro da pergunta.
(() => {
  const secao = document.querySelector('.qa-section');
  if (!secao) return;

  const perguntas = Array.from(secao.querySelectorAll('details.qa'));
  const filtros = secao.querySelector('.qa-topics');
  const palco = secao.querySelector('.qa-stage');
  const player = palco.querySelector('.qa-player');
  const textoDoPalco = palco.querySelector('.qa-stage-copy');
  const video = player.querySelector('video');
  const telaLarga = window.matchMedia('(min-width: 900px)');
  const reduzirMovimento = window.matchMedia('(prefers-reduced-motion: reduce)');
  let atual;

  secao.classList.add('qa-js');
  filtros.hidden = false;

  function preencherPalco(pergunta) {
    const titulo = document.createElement('h3');
    titulo.textContent = pergunta.querySelector('.qa-q').textContent;
    const corpo = pergunta.querySelector('.qa-body').cloneNode(true);
    corpo.querySelectorAll('[id]').forEach((elemento) => elemento.removeAttribute('id'));
    textoDoPalco.replaceChildren(titulo, ...corpo.childNodes);
  }

  function posicionarPlayer() {
    if (!atual) return;
    if (telaLarga.matches) {
      palco.hidden = false;
      palco.prepend(player);
      preencherPalco(atual);
      perguntas.forEach((pergunta) => {
        pergunta.open = false;
      });
    } else {
      palco.hidden = true;
      perguntas.forEach((pergunta) => {
        pergunta.open = pergunta === atual;
      });
      atual.querySelector('.qa-body').prepend(player);
    }
  }

  function selecionar(pergunta, tocar) {
    const mudou = pergunta !== atual;
    atual = pergunta;
    perguntas.forEach((outra) => {
      outra.classList.toggle('is-active', outra === pergunta);
      outra.querySelector('summary').setAttribute('aria-current', String(outra === pergunta));
    });
    if (mudou) {
      video.pause();
      video.poster = pergunta.dataset.poster;
      // Sem vídeo gravado ainda: fica só a capa "Em breve", sem controles.
      if (pergunta.dataset.video) {
        video.src = pergunta.dataset.video;
        video.controls = true;
      } else {
        video.removeAttribute('src');
        video.load();
        video.controls = false;
      }
    }
    posicionarPlayer();
    if (tocar && pergunta.dataset.video) video.play().catch(() => {});
  }

  function recolher() {
    video.pause();
    atual.open = false;
    atual.classList.remove('is-active');
    atual = undefined;
  }

  perguntas.forEach((pergunta) => {
    pergunta.querySelector(':scope > summary').addEventListener('click', (evento) => {
      evento.preventDefault();
      if (!telaLarga.matches && pergunta === atual && pergunta.open) {
        recolher();
        return;
      }
      selecionar(pergunta, true);
      if (!telaLarga.matches) {
        pergunta.scrollIntoView({
          block: 'start',
          behavior: reduzirMovimento.matches ? 'auto' : 'smooth',
        });
      }
    });
  });

  filtros.addEventListener('click', (evento) => {
    const botao = evento.target.closest('[data-topic]');
    if (!botao) return;
    const tema = botao.dataset.topic;
    filtros
      .querySelectorAll('[data-topic]')
      .forEach((outro) => outro.setAttribute('aria-pressed', String(outro === botao)));
    perguntas.forEach((pergunta) => {
      pergunta.hidden = tema !== 'todos' && pergunta.dataset.topic !== tema;
    });
    if (atual && atual.hidden) {
      if (telaLarga.matches)
        selecionar(
          perguntas.find((pergunta) => !pergunta.hidden),
          false,
        );
      else recolher();
    }
  });

  const aoMudarLargura = () => {
    if (telaLarga.matches && !atual)
      selecionar(
        perguntas.find((pergunta) => !pergunta.hidden),
        false,
      );
    else posicionarPlayer();
  };
  if (typeof telaLarga.addEventListener === 'function')
    telaLarga.addEventListener('change', aoMudarLargura);
  else telaLarga.addListener(aoMudarLargura);

  // Abre direto a pergunta indicada no endereço (ex.: #bpc).
  const indicada = perguntas.find((pergunta) => `#${pergunta.id}` === window.location.hash);
  if (indicada) selecionar(indicada, false);
  else if (telaLarga.matches) selecionar(perguntas[0], false);
})();
