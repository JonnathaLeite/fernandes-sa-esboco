// Banner da Home: alterna as imagens de fundo (e, futuramente, o vídeo institucional).
// Imagens ficam na tela por INTERVALO ms; um vídeo fica até terminar.
(() => {
  const midia = document.querySelector('[data-capa]');
  if (!midia) return;

  // No celular, o botão flutuante do WhatsApp cobriria a foto do banner, que já tem
  // o seu próprio botão de WhatsApp. Ele aparece quando a pessoa rola a página.
  const flutuante = document.querySelector('.contact-float');
  const capa = midia.closest('.capa-inicio');
  if (flutuante && capa && 'IntersectionObserver' in window) {
    new IntersectionObserver(
      ([entrada]) => {
        flutuante.classList.toggle('is-recolhido', entrada.intersectionRatio > 0.35);
      },
      { threshold: [0, 0.35, 1] },
    ).observe(capa);
  }

  const slides = Array.from(midia.querySelectorAll('.capa-slide'));

  // As fotos depois da primeira só são baixadas quando a página termina de abrir.
  function carregar(slide) {
    slide.querySelectorAll('[data-srcset]').forEach((el) => {
      el.srcset = el.dataset.srcset;
      el.removeAttribute('data-srcset');
    });
    slide.querySelectorAll('[data-src]').forEach((el) => {
      el.src = el.dataset.src;
      el.removeAttribute('data-src');
    });
  }
  const carregarTodas = () => slides.forEach(carregar);
  if (document.readyState === 'complete') carregarTodas();
  else window.addEventListener('load', carregarTodas, { once: true });
  const controles = document.querySelector('[data-capa-controles]');
  if (slides.length < 2 || !controles) return;

  const INTERVALO = 7000;
  const pontos = controles.querySelector('.capa-pontos');
  const pausa = controles.querySelector('[data-capa-pausa]');
  const reduzirMovimento = window.matchMedia('(prefers-reduced-motion: reduce)');

  let atual = slides.findIndex((slide) => slide.classList.contains('is-ativo'));
  let tocando = !reduzirMovimento.matches;
  let temporizador;

  const botoes = slides.map((_, indice) => {
    const botao = document.createElement('button');
    botao.type = 'button';
    botao.setAttribute('aria-label', `Mostrar imagem ${indice + 1} de ${slides.length}`);
    botao.addEventListener('click', () => {
      mostrar(indice);
      agendar();
    });
    pontos.append(botao);
    return botao;
  });

  function mostrar(indice) {
    slides[atual].classList.remove('is-ativo');
    if (slides[atual].tagName === 'VIDEO') slides[atual].pause();

    atual = (indice + slides.length) % slides.length;
    const slide = slides[atual];
    carregar(slide);
    slide.classList.add('is-ativo');
    botoes.forEach((botao, i) => botao.setAttribute('aria-current', String(i === atual)));

    if (slide.tagName === 'VIDEO') {
      slide.currentTime = 0;
      slide.play().catch(() => agendar());
    }
  }

  function agendar() {
    window.clearTimeout(temporizador);
    pausa.textContent = tocando ? 'Pausar' : 'Reproduzir';
    pausa.setAttribute('aria-pressed', String(!tocando));
    if (!tocando || document.hidden) return;
    // Vídeos avançam sozinhos no evento "ended".
    if (slides[atual].tagName === 'VIDEO' && !slides[atual].paused) return;
    temporizador = window.setTimeout(() => {
      mostrar(atual + 1);
      agendar();
    }, INTERVALO);
  }

  slides
    .filter((slide) => slide.tagName === 'VIDEO')
    .forEach((video) => {
      video.addEventListener('ended', () => {
        if (!tocando) return;
        mostrar(atual + 1);
        agendar();
      });
    });

  pausa.addEventListener('click', () => {
    tocando = !tocando;
    const slide = slides[atual];
    if (slide.tagName === 'VIDEO') {
      if (tocando) slide.play().catch(() => {});
      else slide.pause();
    }
    agendar();
  });

  document.addEventListener('visibilitychange', agendar);

  controles.hidden = false;
  mostrar(atual);
  agendar();
})();
