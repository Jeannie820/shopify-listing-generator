"""Render a portable, local product preview using only relative image paths."""
from html import escape
from urllib.parse import quote


def esc(value):
    return escape(str(value), quote=True)


def label(zh, en):
    return f'<span data-lang="zh">{esc(zh)}</span><span data-lang="en">{esc(en)}</span>'


def gallery(images, lang):
    if not images:
        return '<div class="empty">' + label('暂无商品成图', 'No product images yet') + '</div>'
    thumbs = []
    for i, image in enumerate(images, 1):
        path = image['file'].replace('\\', '/')
        if not path or path.startswith('/') or '..' in path.split('/') or ':' in path:
            raise ValueError('Expected a relative image path inside the export')
        src = './' + quote(path, safe='/')
        alt = image['alt']
        meta = ' '.join(f'data-{k}="{esc(alt.get(k) or i)}"' for k in ('en', 'zh'))
        img = f'<img src="{esc(src)}" alt="{esc(alt.get(lang) or i)}" {meta}>'
        variant = esc(image.get('variant') or '')
        if i == 1:
            first = (f'<button class="hero">{img}<span aria-hidden="true">⤢</span></button>'
                     f'<div class="caption"><span>{variant}</span><b>1 / {len(images)}</b></div>')
        thumbs.append(f'<button data-variant="{variant}" aria-pressed="{str(i == 1).lower()}">{img}</button>')
    alt_text = esc(images[0]['alt'][lang])
    alt_row = (f'<div class="altrow"><span>{alt_text}</span><button data-copy="{alt_text}">'
               f'{label("复制 ALT", "Copy ALT")}</button></div>')
    return first + '<div class="thumbs">' + ''.join(thumbs) + '</div>' + alt_row


def listing(c, lang):
    def copy(key, zh, en):
        return f'<button data-copy="{esc(c[key])}">{esc(zh if lang == "zh" else en)}</button>'
    return (f'<section data-lang="{lang}" lang="{lang}"><h1>{esc(c["title"])}</h1>'
            f'<div class="actions">{copy("title","复制标题","Copy title")}'
            f'{copy("html","复制描述 HTML","Copy description HTML")}</div>'
            f'<div class="description">{c["html"]}</div>'
            f'<div class="seo"><h2>{label("搜索结果预览","Search preview")}</h2>'
            f'<strong>{esc(c["seo_title"])}</strong><p>{esc(c["meta"])}</p>'
            f'<div class="actions">{copy("seo_title","复制 SEO 标题","Copy SEO title")}'
            f'{copy("meta","复制元描述","Copy meta description")}</div></div></section>')


def render(products) -> str:
    """Content fragments in copy.*.html must come from the trusted description builder."""
    langs = [k for k in ('zh', 'en') if not products or k in products[0]['copy']]
    lang = langs[0]
    title = label('商品预览', 'Product preview')
    switch = '<nav><button data-set="zh" aria-pressed="true">中文</button><button data-set="en" aria-pressed="false">English</button></nav>'
    header = f'<header><div><b>Shopify</b> {title}</div>{switch if len(langs)>1 else ""}</header>'
    cards, options = [], []
    for i, p in enumerate(products):
        titles = ' '.join(f'data-{k}="{esc(p["copy"][k]["title"])}"' for k in langs)
        options.append(f'<option value="{i}" {titles}>{i+1}. {esc(p["copy"][lang]["title"])}</option>')
        body = ''.join(listing(p['copy'][k], k) for k in langs)
        notes = ''.join(f'<li>{esc(n)}</li>' for n in p.get('notes', []))
        if notes:
            notes = f'<aside><h2>{label("卖家核对项 · 不含在商品描述中","Seller review · excluded from description")}</h2><ul>{notes}</ul></aside>'
        cards.append(f'<article{" hidden" if i else ""}><div class="gallery">{gallery(p["images"], lang)}</div>'
                     f'<div><small>{esc(p["handle"])}</small>{body}{notes}</div></article>')
    if len(options) > 1:
        header += f'<label>{label("选择商品","Choose product")}<select>{"".join(options)}</select></label>'
    content = ''.join(cards) or label('暂无商品', 'No products')
    name = 'Shopify · 商品预览' if lang == 'zh' else 'Shopify · Product preview'
    return f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>{name}</title>' + HEAD + header + content + END


HEAD = """<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' file:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<style>
*{box-sizing:border-box}html[lang=zh] [data-lang=en],html[lang=en] [data-lang=zh],[hidden]{display:none!important}
body{font:16px/1.65 system-ui,sans-serif;color:#1e3029;background:#fbfcfa;margin:auto;padding:0 5% 4rem;max-width:1360px;overflow-wrap:anywhere}
button,select{font:inherit;font-size:.85rem;background:white;color:#194d40;border:1px solid #ccd9d3;border-radius:9px;cursor:pointer;padding:.55em .9em}
button:hover,select:hover{border-color:#387a61}button:focus-visible,select:focus-visible{outline:3px solid #6cab94}
header,label,.caption,nav,.actions{display:flex;align-items:center;gap:10px}header,.caption{justify-content:space-between}
header{padding:1.3rem 0;margin-bottom:2rem;border-bottom:1px solid #dbe4df;flex-wrap:wrap}header b{font-size:1.25rem;letter-spacing:-.04em;margin-right:.5em}
nav{gap:3px}nav [aria-pressed=true]{background:#174f40;color:white}label{margin-bottom:1.5rem;font-size:.9rem}select{min-width:0;flex:1;max-width:32rem}
article{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:5%;align-items:start}.gallery{position:sticky;top:1rem}
.hero,.thumbs button,.empty{display:block;padding:0;overflow:hidden;background:#eff3ef;aspect-ratio:1;width:100%}.hero{position:relative;cursor:zoom-in;border:0;border-radius:16px}
.hero span{position:absolute;bottom:12px;right:12px;background:#fffffff0;border-radius:50%;font-size:21px;width:36px}.empty{display:grid;place-items:center;color:#53665b;border-radius:16px}
img{display:block;width:100%;height:100%;object-fit:contain}.caption,small{color:#52695e;font-size:.82rem;letter-spacing:.04em}.caption{margin:.7rem 0}
.thumbs{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:7px}.thumbs [aria-pressed=true]{border:2px solid #176448;padding:2px}
.altrow{display:flex;gap:10px;align-items:center;justify-content:space-between;margin-top:.9rem;color:#52695e;font-size:.88rem}.altrow button{flex-shrink:0}
@media(max-height:900px){.gallery{position:static}}
h1{font-size:clamp(1.65rem,3vw,2.45rem);line-height:1.25;letter-spacing:-.035em;margin:.35em 0 .6em}h2,h3{font-size:1.1rem;line-height:1.4;margin:1.4em 0 .5em}
.actions{flex-wrap:wrap}.description,.seo{border-top:1px solid #dbe4df;padding-top:1.2rem;margin-top:1.5rem}.description{overflow:auto}.description>:first-child,.seo h2,aside h2{margin-top:0}
p,ul,ol{margin:.55em 0 1em}ul,ol{padding-left:1.3em}li+li{margin-top:.35em}table{border-collapse:collapse;width:100%}th,td{text-align:left;vertical-align:top;border-bottom:1px solid #dae1dc;padding:.5em}
.seo strong{color:#264d97;font-size:1.15rem;font-weight:500}.seo p{color:#52615c;font-size:.92rem}aside{margin-top:1.8rem;padding:1rem 1.25rem;background:#faf2df;color:#6c501d;border-radius:12px;font-size:.92rem}aside ul{margin-bottom:0}
dialog{border:0;padding:0;background:white;border-radius:12px;max-width:94vw;max-height:94vh}dialog::backdrop{background:#101e1bc9}dialog img{width:auto;height:auto;max-width:93vw;max-height:92vh;cursor:zoom-out}
dialog button{position:absolute;right:8px;top:8px}textarea{display:block;width:min(80vw,36rem);height:16rem;margin:4rem 1rem 1rem}
output{position:fixed;bottom:2rem;left:50%;transform:translateX(-50%);background:#174f40;color:white;border-radius:12px;padding:.65em 1.2em}output:empty{display:none}
@media(max-width:760px){article{grid-template-columns:100%;gap:1.4rem}.gallery{position:static}.empty{aspect-ratio:2}header{margin-bottom:1.25rem}button{padding:.65em}.thumbs{gap:4px}}
</style></head><body>"""

END = """<dialog><button aria-label="关闭 / Close">✕</button><div></div></dialog><output role="status"></output>
<script>
const one=s=>document.querySelector(s), all=s=>[...document.querySelectorAll(s)], root=document.documentElement;
const modal=one('dialog'), panel=one('dialog div'), msg=one('output');let timer;
function syncAlt(g){const text=g.querySelector('.hero img')?.alt;if(!text)return;
 g.querySelector('.altrow>span').textContent=text;g.querySelector('.altrow button').dataset.copy=text;}
one('select')?.addEventListener('change',e=>{all('article').forEach((a,i)=>a.hidden=i!==e.target.selectedIndex);window.scrollTo(0,0)});
modal.onclick=e=>{if(!e.target.matches('textarea'))modal.close()};
document.addEventListener('click',async e=>{
 const b=e.target.closest('button');if(!b)return;
 const {set,copy,variant}=b.dataset;
 if(set){
   root.lang=set;document.title='Shopify · '+(set==='zh'?'商品预览':'Product preview');
   all('[data-set]').forEach(x=>x.setAttribute('aria-pressed',x===b));
   all('option').forEach((x,i)=>x.textContent=(i+1)+'. '+x.dataset[set]);
   all('.gallery img').forEach(x=>x.alt=x.dataset[set]);all('.gallery').forEach(syncAlt);
 }else if(variant!==undefined){
   const g=b.closest('.gallery'), thumbs=[...g.querySelectorAll('[data-variant]')];
   thumbs.forEach(x=>x.setAttribute('aria-pressed',x===b));g.querySelector('.hero img').replaceWith(b.firstElementChild.cloneNode());
   g.querySelector('.caption span').textContent=variant;g.querySelector('.caption b').textContent=(thumbs.indexOf(b)+1)+' / '+thumbs.length;syncAlt(g);
 }else if(b.matches('.hero')){panel.replaceChildren(b.firstElementChild.cloneNode());modal.showModal()}
 else if(copy!==undefined){
   try{await navigator.clipboard.writeText(copy)}catch{
     const t=document.createElement('textarea');t.readOnly=true;t.value=copy;panel.replaceChildren(t);modal.showModal();t.select();
     try{if(!document.execCommand('copy'))return}catch{return}modal.close()
   }
   msg.textContent=root.lang==='zh'?'已复制':'Copied';clearTimeout(timer);timer=setTimeout(()=>msg.textContent='',1600)
 }
});
</script></body></html>"""
