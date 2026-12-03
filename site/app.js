// Renderiza os cards de data/noticias.json. Sem build, sem dependências.
const DATA = 'data/noticias.json';
const lista = document.getElementById('lista');
const filtros = document.getElementById('filtros');

const escapar = (t) =>
  String(t ?? '').replace(/[&<>"']/g, (c) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  })[c]);

const formatarData = (iso) => {
  const d = new Date(iso + 'T00:00:00');
  if (Number.isNaN(d.getTime())) return escapar(iso);
  return d.toLocaleDateString('pt-BR', { day: '2-digit', month: 'short', year: 'numeric' });
};

const card = (n) => {
  const titulo = escapar(n.titulo);
  const link = n.url
    ? `<a href="${escapar(n.url)}" target="_blank" rel="noopener noreferrer">${titulo}</a>`
    : titulo;
  return `
    <li class="card">
      <div class="card__meta">
        ${n.categoria ? `<span class="card__categoria">${escapar(n.categoria)}</span>` : ''}
        <time datetime="${escapar(n.data)}">${formatarData(n.data)}</time>
        ${n.fonte ? `<span>${escapar(n.fonte)}</span>` : ''}
      </div>
      <h2 class="card__titulo">${link}</h2>
      ${n.resumo ? `<p class="card__resumo">${escapar(n.resumo)}</p>` : ''}
    </li>`;
};

const render = (noticias, categoria) => {
  const visiveis = categoria ? noticias.filter((n) => n.categoria === categoria) : noticias;
  const ordenadas = [...visiveis].sort((a, b) => String(b.data).localeCompare(String(a.data)));
  lista.innerHTML = ordenadas.length
    ? ordenadas.map(card).join('')
    : '<li class="vazio">Nenhuma notícia nesta categoria.</li>';
};

fetch(DATA)
  .then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })
  .then(({ noticias = [] }) => {
    const categorias = [...new Set(noticias.map((n) => n.categoria).filter(Boolean))];
    const botao = (rotulo, valor) => `<button class="filtro" type="button" data-categoria="${escapar(valor)}" aria-pressed="false">${escapar(rotulo)}</button>`;

    filtros.innerHTML = botao('Todas', '') + categorias.map((c) => botao(c, c)).join('');
    filtros.querySelector('[data-categoria=""]').setAttribute('aria-pressed', 'true');

    filtros.addEventListener('click', (e) => {
      const b = e.target.closest('.filtro');
      if (!b) return;
      filtros.querySelectorAll('.filtro').forEach((x) => x.setAttribute('aria-pressed', 'false'));
      b.setAttribute('aria-pressed', 'true');
      render(noticias, b.dataset.categoria);
    });

    render(noticias, '');
  })
  .catch(() => {
    lista.innerHTML = '<li class="vazio">Não foi possível carregar as notícias. Rode o site por um servidor local (não abra o arquivo direto).</li>';
  });

document.getElementById('data-atual').textContent =
  new Date().toLocaleDateString('pt-BR', { weekday: 'long', day: '2-digit', month: 'long', year: 'numeric' });
document.getElementById('ano').textContent = new Date().getFullYear();
