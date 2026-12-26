"""Check a typed knowledge graph and export a searchable, offline course page."""
import argparse
import json
import re
from html import escape
from pathlib import Path
from graphlib import TopologicalSorter
from urllib.parse import urlsplit


def link(path):
    if not path:
        return ""
    parts = urlsplit(path)
    if ("\\" in path or any(ord(c) < 33 for c in path) or
        not ((parts.scheme == "https" and parts.hostname) or
             (not parts.scheme and not parts.netloc and not path.startswith("/")
              and ".." not in path.split("/") and ":" not in path))):
        raise ValueError("Use https or a relative course resource")
    return f'<a href="{escape(path, quote=True)}">打开学习资源</a>'


def build(source, target):
    data = json.loads(source.read_text(encoding="utf-8-sig"))
    nodes, adj, seen = {}, {}, set()
    dag = TopologicalSorter()
    for n in data["nodes"]:
        key = n["id"]
        if not re.fullmatch("[a-zA-Z][a-zA-Z0-9_-]*", key) or key in nodes:
            raise ValueError(f"Invalid or duplicate id: {key}")
        if not all(n[field].strip() for field in ("name", "definition", "source")):
            raise ValueError(f"Missing evidence or text: {key}")
        nodes[key], adj[key] = n, []
        dag.add(key)
    if not nodes:
        raise ValueError("No concepts")
    for e in data["edges"]:
        a, rel, b = e["from"], e["relation"], e["to"]
        if (a not in nodes or b not in nodes or a == b or not rel.strip()
                or not e["source"].strip() or (a, rel, b) in seen):
            raise ValueError(f"Invalid edge: {a} {rel} {b}")
        seen.add((a, rel, b))
        if rel == "先修":
            dag.add(b, a)
        for x, y, arrow in [(a, b, "→"), (b, a, "←")]:
            adj[x].append(f'<li>{arrow} {escape(rel)} <a href="#n-{y}">'
                          f'{escape(nodes[y]["name"])}</a> · {escape(e["source"])}</li>')
    order = list(dag.static_order())
    title = escape(data["title"])
    html = [f'<!doctype html><html lang="zh"><meta charset="utf-8"><title>{title}</title>',
            """<meta name="viewport" content="width=device-width,initial-scale=1">
<style>body{margin:auto;padding:4vw;max-width:54rem;line-height:1.65;
font:17px/1.65 Arial,"Microsoft YaHei",sans-serif;overflow-wrap:anywhere;color:#182641}
a{display:inline-block;min-height:44px;line-height:44px;color:#164490}
input{font:inherit;width:92%;padding:10px}article{border-top:1px solid #bed1dc}
article:target{border-color:#163e95}small{color:#425577}nav a{margin-right:1em}</style>""",
            f'<h1>{title}</h1><label>筛选概念 <input type="search"></label><nav>']
    for k in order:
        html.append(f'<a href="#n-{k}">{escape(nodes[k]["name"])}</a>')
    html.append("</nav><p>→ 表示从当前概念出发，← 表示指向当前概念。</p>")
    for k in order:
        n = nodes[k]
        if not adj[k]:
            print("Isolated:", k)
        html.append(f'<article id="n-{k}"><h2>{escape(n["name"])}</h2>'
                    f'<p>{escape(n["definition"])}</p><small>{escape(n["source"])}</small>'
                    f'<ul>{"".join(adj[k])}</ul>{link(n.get("resource"))}</article>')
    html.append("""<script>
const search=document.querySelector("input");
function filter(){
 for(const el of document.querySelectorAll("article,nav a")){
   const title=el.querySelector("h2")||el;
   el.hidden=!title.textContent.toLowerCase().includes(search.value.trim().toLowerCase());
 }
}
search.oninput=filter;
document.addEventListener("click",e=>{
 if(e.target.closest('a[href^="#n-"]')){search.value="";filter()}
});
</script><style>[hidden]{display:none}</style></html>""")
    target.mkdir(parents=True, exist_ok=False)
    (target/"index.html").write_text("\n".join(html), encoding="utf8")
    (target/"graph.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf8")
    print(len(nodes), "concepts,", len(seen), "edges")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    build(args.source, args.output)
