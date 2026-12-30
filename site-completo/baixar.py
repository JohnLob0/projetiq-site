"""Baixa do WordPress (leitura pública) os artigos do blog da ProjetIQ para dados/artigos.json."""
import json, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

API = "https://cms.projetiq.com.br/wp-json/wp/v2/"
AQUI = Path(__file__).parent

def pega(caminho):
    for tentativa in range(4):
        try:
            req = urllib.request.Request(API + caminho, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r), r.headers
        except Exception:
            if tentativa == 3: raise
            time.sleep(2 * (tentativa + 1))

def principal():
    campos = "id,slug,date_gmt,modified_gmt,title,excerpt,content,featured_media,categories"
    por = 50
    total = int(pega("posts?per_page=1&_fields=id")[1]["X-WP-Total"])
    paginas = -(-total // por)
    with ThreadPoolExecutor(3) as ex:
        artigos = [a for p in ex.map(lambda n: pega(f"posts?per_page={por}&page={n}&_fields={campos}")[0], range(1, paginas + 1)) for a in p]
        artigos = list({a["id"]: a for a in artigos}.values())
        assert len(artigos) == total, (len(artigos), total)
        ids = sorted({a["featured_media"] for a in artigos if a["featured_media"]})
        lotes = [ids[i:i + 100] for i in range(0, len(ids), 100)]
        midias = {}
        for lote in ex.map(lambda l: pega("media?per_page=100&_fields=id,source_url,alt_text,media_details&include=" + ",".join(map(str, l)))[0], lotes):
            for m in lote:
                tam = (m.get("media_details") or {}).get("sizes") or {}
                g = tam.get("large") or tam.get("full") or {}
                midias[m["id"]] = {"url": g.get("source_url") or m["source_url"], "w": g.get("width"), "h": g.get("height"), "alt": m.get("alt_text", "")}
    categorias = {c["id"]: c["name"] for c in pega("categories?per_page=100&_fields=id,name")[0]}
    (AQUI / "dados").mkdir(exist_ok=True)
    (AQUI / "dados" / "artigos.json").write_text(json.dumps({"artigos": artigos, "midias": midias, "categorias": categorias}, ensure_ascii=False), encoding="utf-8")
    print(len(artigos), "artigos;", len(midias), "de", len(ids), "imagens de capa;", categorias)

if __name__ == "__main__":
    principal()
