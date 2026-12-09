// Links de e-mail: além de abrir o app de e-mail, copiam o endereço e avisam.
// Ajuda em computadores sem programa de e-mail configurado, onde o mailto não faz nada.
(() => {
  const links = document.querySelectorAll('a[href^="mailto:"]');
  if (!links.length || !navigator.clipboard) return;

  const aviso = document.createElement('p');
  aviso.className = 'aviso-copiado';
  aviso.setAttribute('role', 'status');
  aviso.hidden = true;
  document.body.append(aviso);
  let tempo;

  links.forEach((link) => {
    const endereco = link.href.replace('mailto:', '').split('?')[0];
    link.title = endereco;
    link.addEventListener('click', () => {
      navigator.clipboard
        .writeText(endereco)
        .then(() => {
          aviso.textContent = `E-mail copiado: ${endereco}`;
          aviso.hidden = false;
          clearTimeout(tempo);
          tempo = setTimeout(() => {
            aviso.hidden = true;
          }, 3500);
        })
        .catch(() => {});
    });
  });
})();
