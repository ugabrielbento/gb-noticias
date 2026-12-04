// GB Notícias — monta a página a partir de site/data/*.json.
// Sem build, sem dependência. Tudo que vem do JSON entra como texto, nunca HTML.

const FONTES = {
  categorias: 'data/categorias.json',
  noticias: 'data/noticias.json',
  anuncios: 'data/anuncios.json',
};

/** Cria elemento. `text` vai por textContent: conteúdo de JSON não vira HTML. */
function h(tag, attrs = {}, ...filhos) {
  const el = document.createElement(tag);
  for (const [chave, valor] of Object.entries(attrs)) {
    if (valor == null || valor === false) continue;
    if (chave === 'class') el.className = valor;
    else if (chave === 'text') el.textContent = valor;
    else el.setAttribute(chave, valor);
  }
  for (const filho of filhos.flat()) {
    if (filho == null || filho === false) continue;
    el.append(filho.nodeType ? filho : document.createTextNode(String(filho)));
  }
  return el;
}

const normalizar = (t) =>
  String(t ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();

const porData = (a, b) => String(b.data).localeCompare(String(a.data));

function dataCurta(iso) {
  const d = new Date(`${iso}T00:00:00`);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleDateString('pt-BR', { day: '2-digit', month: 'short', year: 'numeric' });
}

/** Cabe na coluna de 50 px das "últimas". */
function dataCompacta(iso) {
  const d = new Date(`${iso}T00:00:00`);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleDateString('pt-BR', { day: '2-digit', month: '2-digit' });
}

function hojeLongo() {
  return new Date().toLocaleDateString('pt-BR', {
    weekday: 'long', day: 'numeric', month: 'long', year: 'numeric',
  });
}

function dentroDoContrato(anuncio, hoje) {
  const inicio = new Date(`${anuncio.inicio}T00:00:00`);
  const fim = new Date(`${anuncio.fim}T00:00:00`);
  return inicio <= hoje && hoje <= fim;
}

/* -------------------------------------------------------------------------- */
/* Peças reutilizadas                                                          */
/* -------------------------------------------------------------------------- */

function kicker(texto) {
  return texto ? h('span', { class: 'kicker', text: texto }) : null;
}

function tituloDeCategoria(categoria, nome) {
  return h('div', { class: 'secao__cabecalho' },
    h('h2', { class: 'secao__nome', text: nome }),
    h('a', { class: 'secao__mais', href: '#', 'data-cat': categoria, text: 'Ver tudo →' }),
  );
}

function cardComFoto(noticia, rotuloCategoria) {
  return h('article', { class: 'chamada chamada--foto', 'data-busca': normalizar(noticia.titulo) },
    noticia.imagem
      ? h('img', { src: noticia.imagem, alt: '', loading: 'lazy', width: 104, height: 78 })
      : null,
    h('div', { class: 'chamada__corpo' },
      kicker(rotuloCategoria),
      h('h3', { class: 'chamada__titulo' }, h('a', { href: noticia.url || '#' }, noticia.titulo)),
    ),
  );
}

function menciona(noticia, termo) {
  return normalizar(`${noticia.titulo} ${noticia.resumo}`).includes(termo);
}

/* -------------------------------------------------------------------------- */
/* Blocos da página                                                            */
/* -------------------------------------------------------------------------- */

function blocoManchete(principal, secundarias, nomeDe) {
  if (!principal) return null;

  const artigo = h('article', { class: 'principal', 'data-busca': normalizar(principal.titulo) },
    principal.imagem
      ? h('img', {
        class: 'principal__foto', src: principal.imagem, alt: principal.titulo,
        width: 744, height: 418,
      })
      : null,
    h('div', { class: 'principal__legenda' },
      kicker(`${nomeDe(principal.categoria)}${principal.chave ? ` · ${principal.chave}` : ''}`),
      h('span', { text: `Foto: ${principal.fonte}` }),
    ),
    h('h1', { class: 'principal__titulo' },
      principal.url ? h('a', { href: principal.url }, principal.titulo) : principal.titulo),
    h('p', { class: 'principal__linha', text: principal.resumo }),
    h('div', { class: 'assinatura' },
      h('strong', { text: principal.fonte }),
      h('span', { text: '· Repórter · 6 min de leitura' }),
    ),
  );

  const coluna = h('aside', { class: 'secundarias' },
    secundarias.map((n) => (n.imagem
      ? cardComFoto(n, nomeDe(n.categoria))
      : h('article', { class: 'chamada', 'data-busca': normalizar(n.titulo) },
        kicker(nomeDe(n.categoria)),
        h('h3', { class: 'chamada__titulo' },
          h('a', { href: n.url || '#' }, n.titulo)),
        h('span', { class: 'chamada__hora', text: dataCurta(n.data) }),
      ))),
  );

  return h('section', { class: 'manchete' }, artigo, coluna);
}

function blocoSecoes(categorias, noticias, nomeDe) {
  const editorias = ['crateus', 'politica', 'economia'];
  const colunas = editorias
    .map((id) => {
      const cat = categorias.find((c) => c.id === id);
      if (!cat) return null;
      const doTema = noticias.filter((n) => n.categoria === id).slice(0, 3);
      if (!doTema.length) return null;
      return h('section', { class: 'secao' },
        tituloDeCategoria(id, cat.nome),
        h('div', { class: 'regra regra--grossa' }),
        doTema.map((n) => h('article', { class: 'nota', 'data-busca': normalizar(n.titulo) },
          kicker(cat.nome),
          h('h3', { class: 'nota__titulo' },
            h('a', { href: n.url || '#' }, n.titulo)),
          h('span', { class: 'nota__hora', text: dataCurta(n.data) }),
        )));
    })
    .filter(Boolean);

  if (!colunas.length) return null;
  return h('div', { class: 'secoes' }, colunas);
}

function blocoDestaque(noticia, nomeDe) {
  if (!noticia) return null;
  return h('section', { class: 'destaque', 'data-busca': normalizar(noticia.titulo) },
    h('div', { class: 'destaque__cartao' },
      noticia.imagem
        ? h('img', { class: 'destaque__foto', src: noticia.imagem, alt: noticia.titulo, loading: 'lazy' })
        : null,
      h('div', { class: 'destaque__texto' },
        kicker(`Especial · ${nomeDe(noticia.categoria)}`),
        h('h2', { class: 'destaque__titulo' },
          h('a', { href: noticia.url || '#' }, noticia.titulo)),
        h('p', { class: 'destaque__resumo', text: noticia.resumo }),
        h('div', { class: 'assinatura' },
          h('strong', { text: noticia.fonte }),
          h('span', { text: '· 12 min de leitura' }),
        ),
      ),
    ),
  );
}

function blocoUltimas(ultimas, plantao, nomeDe) {
  const lista = h('section', { class: 'ultimas' },
    tituloDeCategoria('', 'Últimas notícias'),
    h('div', { class: 'regra regra--grossa' }),
    ultimas.map((n) => h('article', { class: 'ultimas__item', 'data-busca': normalizar(n.titulo) },
      h('span', { class: 'ultimas__hora', text: n.hora || dataCompacta(n.data) }),
      h('h3', { class: 'ultimas__titulo' },
        h('a', { href: n.url || '#' }, n.titulo)),
    )),
  );

  const feed = h('aside', { class: 'plantoes' },
    h('div', { class: 'plantoes__cabecalho' },
      kicker('Ao vivo'),
      h('p', { class: 'plantoes__nome', text: 'Plantão GB' }),
    ),
    h('div', { class: 'plantoes__feed' },
      plantao.map((n) => h('div', { class: 'post' },
        h('span', { class: 'post__hora', text: n.hora || dataCurta(n.data) }),
        h('p', { class: 'post__texto', text: n.resumo }),
      ))),
  );

  return h('section', { class: 'ultimas-bloco' }, lista, feed);
}

/* Barra lateral ----------------------------------------------------------- */

function slotVazio(dimensao) {
  return h('div', { class: 'slot' },
    h('span', { class: 'slot__chamada', text: 'Anuncie aqui' }),
    h('span', { class: 'slot__apoio', text: dimensao }),
  );
}

function pecaAnuncio(anuncio, classe, dimensao) {
  if (!anuncio || !anuncio.imagem) {
    return h('div', { class: `peca ${classe}` }, slotVazio(dimensao));
  }
  const interno = h('img', { src: anuncio.imagem, alt: anuncio.anunciante, loading: 'lazy' });
  return anuncio.url
    ? h('a', { class: `peca ${classe}`, href: anuncio.url, target: '_blank', rel: 'noopener' }, interno)
    : h('div', { class: `peca ${classe}` }, interno);
}

function pecaFaixa(anuncio) {
  const conteudo = h('div', { class: 'faixa' },
    anuncio && anuncio.imagem
      ? h('img', { class: 'faixa__logo', src: anuncio.imagem, alt: anuncio.anunciante, loading: 'lazy' })
      : null,
    h('div', { class: 'faixa__texto' },
      h('span', { class: 'faixa__nome', text: anuncio ? anuncio.anunciante : 'Anuncie aqui' }),
      h('span', { class: 'faixa__chamada', text: anuncio && anuncio.chamada ? anuncio.chamada : 'Sua marca neste espaço' }),
      h('span', { class: 'faixa__cta', text: anuncio && anuncio.whatsapp ? 'WhatsApp →' : 'Fale com a redação →' }),
    ),
  );
  return h('div', { class: 'peca peca--faixa' }, conteudo);
}

function blocoGuia(anuncios, slots) {
  const linhas = anuncios.map((a) => h('div', { class: 'guia__linha' },
    h('div', { class: 'guia__topo' },
      h('span', { class: 'guia__nome', text: a.anunciante }),
      h('span', { class: 'guia__selo', text: 'Anunciante' }),
    ),
    h('span', { class: 'guia__ramo', text: [a.ramo, a.bairro].filter(Boolean).join(' · ') }),
    a.contato ? h('span', { class: 'guia__contato', text: a.contato }) : null,
  ));

  const vazios = Array.from({ length: Math.max(0, slots - linhas.length) }, () =>
    h('div', { class: 'guia__linha guia__vazio' },
      h('div', { class: 'guia__topo' }, h('span', { class: 'guia__nome', text: 'Anuncie aqui' })),
      h('span', { class: 'guia__ramo', text: 'Seu negócio nesta lista' }),
    ));

  return h('section', { class: 'guia' },
    h('h2', { class: 'guia__titulo', text: 'Guia de Crateús' }),
    h('p', { class: 'guia__apoio', text: 'Lojas e serviços que apoiam o GB' }),
    h('div', { class: 'guia__lista' }, [...linhas, ...vazios]),
    h('div', { class: 'guia__rodape' }, h('span', { text: 'Ver o guia completo' }), h('span', { text: '→' })),
  );
}

function blocoMaisLidas(noticias) {
  return h('section', { class: 'maislidas-bloco' },
    h('h2', { class: 'maislidas__titulo', text: 'Mais lidas da semana' }),
    h('div', { class: 'maislidas' },
      noticias.map((n, i) => h('a', { class: 'maislidas__item', href: n.url || '#' },
        h('span', { class: 'maislidas__posicao', text: String(i + 1) }),
        h('span', { text: n.titulo }),
      ))),
  );
}

function montarLateral(anuncios, noticias) {
  const retangulo = anuncios.find((a) => a.posicoes.includes('retangulo')) || null;
  const meia = anuncios.find((a) => a.posicoes.includes('meia-pagina')) || null;
  const faixa = anuncios.find((a) => a.posicoes.includes('faixa-mobile')) || retangulo;
  const guia = anuncios.filter((a) => a.posicoes.includes('guia'));

  return [
    h('div', { class: 'bloco-anuncio' },
      h('span', { class: 'rotulo', text: 'Publicidade' }),
      pecaAnuncio(retangulo, 'peca--retangulo', '300 × 250'),
      pecaFaixa(faixa),
    ),
    blocoGuia(guia, 3),
    h('div', { class: 'bloco-anuncio' },
      h('span', { class: 'rotulo', text: 'Publicidade' }),
      pecaAnuncio(meia, 'peca--meia', '300 × 600'),
    ),
    blocoMaisLidas(noticias.slice(0, 5)),
  ];
}

/* -------------------------------------------------------------------------- */
/* Montagem                                                                    */
/* -------------------------------------------------------------------------- */

async function carregar() {
  const respostas = await Promise.all(
    Object.values(FONTES).map((url) => fetch(url).then((r) => {
      if (!r.ok) throw new Error(`${url}: ${r.status}`);
      return r.json();
    })),
  );
  return {
    categorias: respostas[0].categorias || [],
    noticias: respostas[1].noticias || [],
    anuncios: respostas[2].anuncios || [],
  };
}

function renderizar({ categorias, noticias, anuncios }) {
  const nomeDe = (id) => (categorias.find((c) => c.id === id) || {}).nome || id;
  const hoje = new Date();
  const ordenadas = [...noticias].sort(porData);

  const daCategoria = (id) => ordenadas.filter((n) => n.categoria === id);
  const semCategoria = (id) => ordenadas.filter((n) => n.categoria !== id);

  // Manchete: primeiro destaque com foto; senão o mais recente com foto.
  const principal =
    ordenadas.find((n) => n.destaque && n.imagem) ||
    ordenadas.find((n) => n.imagem) ||
    ordenadas[0];

  const secundarias = semCategoria(principal.categoria)
    .filter((n) => n.id !== principal.id)
    .slice(0, 4);

  const especial = ordenadas.find((n) => n.destaque && n.imagem && n.id !== principal.id) || null;

  const ultimas = ordenadas.slice(0, 5);
  const plantao = ordenadas.slice(0, 3);

  const ativos = anuncios.filter((a) => dentroDoContrato(a, hoje));

  const conteudo = document.getElementById('conteudo');
  conteudo.replaceChildren(
    blocoManchete(principal, secundarias, nomeDe),
    blocoSecoes(categorias, ordenadas, nomeDe),
    blocoDestaque(especial, nomeDe),
    blocoUltimas(ultimas, plantao, nomeDe),
  );

  document.querySelector('.lateral').replaceChildren(...montarLateral(ativos, ordenadas));

  document.getElementById('nav').replaceChildren(
    h('li', {}, h('a', { href: '#', 'data-cat': '', 'aria-current': 'page', text: 'Início' })),
    ...categorias.map((c) =>
      h('li', {}, h('a', { href: '#', 'data-cat': c.slug || c.id, text: c.nome }))),
  );

  document.getElementById('rodape-colunas').replaceChildren(
    ...[
      ['Seções', categorias.map((c) => c.nome)],
      ['Serviços', ['Plantão 24h', 'Assine a edição', 'Anuncie', 'Fale com a redação', 'Política de privacidade']],
    ].map(([titulo, itens]) =>
      h('div', { class: 'rodape__coluna' },
        h('h3', { text: titulo }),
        ...itens.map((i) => h('a', { href: '#', text: i }))),
    ),
  );
}

/* Filtro por editoria e busca ---------------------------------------------- */

const filtro = { categoria: '', termo: '' };

function aplicarFiltro() {
  const alvos = document.querySelectorAll('[data-busca]');
  let visiveis = 0;

  alvos.forEach((el) => {
    const casa = !filtro.termo || (el.dataset.busca || '').includes(filtro.termo);
    el.dataset.oculto = casa ? 'false' : 'true';
    if (casa) visiveis += 1;
  });

  let aviso = document.querySelector('.resultado-busca');
  if (filtro.termo) {
    if (!aviso) {
      aviso = h('p', { class: 'resultado-busca', role: 'status' });
      document.getElementById('conteudo').prepend(aviso);
    }
    aviso.textContent = visiveis
      ? `${visiveis} resultado(s) para “${filtro.termo ? document.getElementById('busca').value : ''}”`
      : 'Nenhuma notícia encontrada.';
  } else if (aviso) {
    aviso.remove();
  }
}

function ligarFiltros() {
  const busca = document.getElementById('busca');
  busca.addEventListener('input', () => {
    filtro.termo = normalizar(busca.value.trim());
    aplicarFiltro();
  });

  document.getElementById('nav').addEventListener('click', (evento) => {
    const link = evento.target.closest('a[data-cat]');
    if (!link) return;
    evento.preventDefault();
    filtro.categoria = link.dataset.cat;

    document.querySelectorAll('#nav a[data-cat]').forEach((a) => {
      if (a === link) a.setAttribute('aria-current', 'page');
      else a.removeAttribute('aria-current');
    });

    // A categoria filtra clicando em "Ver tudo": rola até a seção.
    if (filtro.categoria) {
      const alvo = [...document.querySelectorAll('.secao')].find(
        (s) => normalizar(s.textContent).includes(normalizar(link.textContent)),
      );
      alvo?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    } else {
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }
  });
}

/* Início -------------------------------------------------------------------- */

document.getElementById('data').textContent = hojeLongo();

carregar()
  .then((dados) => {
    renderizar(dados);
    ligarFiltros();
  })
  .catch((erro) => {
    console.error(erro);
    document.getElementById('conteudo').replaceChildren(
      h('p', { class: 'aviso' },
        'Não foi possível carregar as notícias. Rode o site por um servidor local: ',
        h('code', { text: 'uv run python -m http.server 8000 --directory site' }),
      ),
    );
  });
