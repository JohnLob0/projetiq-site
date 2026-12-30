// Busca do blog: carrega a lista de títulos só quando a pessoa usa o campo ou o filtro.
{
  const f = document.getElementById('busca'), base = f.dataset.base, lista = document.getElementById('lista'), pag = document.querySelector('.paginas'), conta = document.getElementById('conta');
  const original = lista.innerHTML, limpa = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  let indice;
  const p = +new URLSearchParams(location.search).get('page');
  if (p > 1) location.replace(base + 'blog/page/' + p);
  async function buscar() {
    const termos = limpa(f.q.value).split(/\s+/).filter(Boolean), cat = f.cat.value;
    if (!termos.length && !cat) { lista.innerHTML = original; pag.hidden = false; conta.textContent = ''; return; }
    try { indice ??= await fetch(base + 'blog/indice.json').then(r => { if (!r.ok) throw 0; return r.json(); }); }
    catch { conta.textContent = 'A busca não carregou. Tente de novo em instantes.'; return; }
    const achados = indice.filter(([, t, c]) => (!cat || c.includes(+cat)) && termos.every(x => limpa(t).includes(x)));
    lista.replaceChildren(...achados.slice(0, 60).map(([s, t]) => {
      const li = document.createElement('li'), h = document.createElement('h3'), a = document.createElement('a');
      a.href = base + 'blog/' + s; a.textContent = t; h.append(a); li.append(h); return li;
    }));
    pag.hidden = true;
    conta.textContent = achados.length ? (achados.length > 60 ? `${achados.length} artigos. Estes são os 60 mais recentes.` : achados.length === 1 ? '1 artigo.' : `${achados.length} artigos.`) : 'Nenhum artigo com essas palavras.';
  }
  let t; f.addEventListener('input', () => { clearTimeout(t); t = setTimeout(buscar, 200); });
  f.addEventListener('submit', e => { e.preventDefault(); buscar(); });
}
