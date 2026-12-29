"""Turn an agent-written manifest and selected local images into a bilingual listing bundle."""
import argparse
import csv
from html import escape
import json
from pathlib import Path
import re
import shutil
import tempfile
import zipfile

from runtime import inspect_image, read_json, require
from preview import render

LABELS = {
    "zh": ("商品亮点", "规格与包装", "常见问题", "商品标题", "简短介绍", "搜索标题", "元描述"),
    "en": ("Highlights", "Product details", "FAQ", "Product title", "Short description", "SEO title", "Meta description"),
}
# No third-party destinations or tracking in generated fields.
OUTSIDE = re.compile(r"(?i)(?:[a-z]{2,12}://|\bwww\.|\bmailto:|\butm_\w+=|\]\s*\(|<\s*/?\s*[a-z]+(?:\s|>)|//[a-z0-9.-]+\.[a-z]{2,})")
PRIVATE = re.compile(r"(?:/(?:Users|home|private|mnt|tmp|var)/|[A-Za-z]:\\|\x00|[\x01-\x08\x0b-\x1f])")


def clean(value, name, limit=None):
    require(isinstance(value, str) and value.strip(), f"{name} 需要非空文本")
    value = value.strip()
    require(not OUTSIDE.search(value) and not PRIVATE.search(value), f"{name} 请去掉外部链接、标记或私人路径")
    if limit:
        require(len(value) <= limit, f"{name} 共 {len(value)} 字符，精简至 {limit} 以内")
    return value


def values(obj, field):
    arr = obj.get(field, [])
    require(isinstance(arr, list), field + " 需要数组")
    return [clean(v, field) for v in arr]


def pairs(obj, field):
    arr = obj.get(field, [])
    require(isinstance(arr, list) and all(isinstance(v, list) and len(v)==2 for v in arr),
            field + " 需要两列数组")
    return [(clean(a, field), clean(b, field)) for a,b in arr]


def listing(c, lang):
    headings = LABELS[lang]
    title = clean(c.get("title"), "title")
    short = clean(c.get("short"), "short")
    seo = clean(c.get("seo_title"), "seo_title", 70)
    meta = clean(c.get("meta"), "meta", 160)
    paragraphs = values(c, "body")
    points = values(c, "benefits")
    specs, faq = pairs(c, "specs"), pairs(c, "faq")
    desc = [f"<p>{escape(v)}</p>" for v in [short]+paragraphs]
    if points:
        desc += [f"<h2>{headings[0]}</h2>", "<ul>"] + [f"<li>{escape(pt)}</li>" for pt in points] + ["</ul>"]
    if specs:
        desc += [f"<h2>{headings[1]}</h2>", "<ul>"]
        desc += [f"<li><strong>{escape(a)}</strong>　{escape(b)}</li>" for a,b in specs] + ["</ul>"]
    if faq:
        desc += [f"<h2>{headings[2]}</h2>"]
        for q,a in faq:
            desc += [f"<h3>{escape(q)}</h3>", f"<p>{escape(a)}</p>"]
    return dict(title=title, short=short, html="\n".join(desc), seo_title=seo, meta=meta)


def table(path, rows):
    # Review spreadsheets only. Prevent formula interpretation of unusual text or SKUs.
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer=csv.writer(f)
        for row in rows:
            writer.writerow([("'" if str(v).lstrip().startswith(("=","+","-","@")) else "")+str(v) for v in row])


def main_product(p, base, folder, languages, fields, media):
    handle=clean(p.get("handle"),"handle")
    require(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",handle) and len(handle)<=150, "使用简短小写英文或数字，词间用短横线")
    dest=folder/handle
    require(not dest.exists(), "同批商品 handle 重复，请合并变体或区分款式")
    dest.mkdir()
    notes=values(p, "notes")
    variants=values(p,"variants")
    require(len(set(variants))==len(variants),"变体名称重复")
    data=p["copy"]
    require(set(data)==set(languages), "所有款式都要提供本次选定的语言版本")
    copies={}
    for lang in languages:
        c=listing(data[lang],lang)
        copies[lang]=c
        (dest/f"description-{lang}.html").write_text(c["html"],encoding="utf-8")
        lines=[f"URL handle\n{handle}"]
        for label,k in zip(LABELS[lang][3:], ("title","short","seo_title","meta")):
            lines.append(f"{label}\n{c[k]}")
        (dest/f"fields-{lang}.txt").write_text("\n\n".join(lines)+"\n",encoding="utf-8")
        fields.append([handle,lang,c["title"],c["short"],c["html"],c["seo_title"],c["meta"]])
    for key in ("specs","benefits","faq"):
        require(len({len(data[lang].get(key,[])) for lang in languages})==1, f"{handle} 两版 {key} 条数不一致")
    photos, seen = [], set()
    expect=p.get("expected",7)
    require(type(expect) is int and expect>=0,"expected 需要非负整数")
    for n,item in enumerate(p.get("images",[]),1):
        slot=clean(item.get("slot"), "slot")
        require(re.fullmatch(r"[a-z0-9][a-z0-9-]{0,47}",slot), "slot 使用小写字母、数字、短横线")
        require(item.get("checked") is True,"仅加入已查看并与原物核对的图片")
        src=base/item["file"]
        require(not src.is_symlink() and src.resolve().is_relative_to(base) and src.is_file(), "交付图片须为清单所在工作目录内的实际文件")
        info=inspect_image(src)
        require(info["sha256"] not in seen, "同款请勿重复交付相同的图片")
        seen.add(info["sha256"])
        usage=item.get("origin")
        require(usage in ("original","generated","edited"),"origin 应为 original、generated 或 edited")
        belongs=values(item,"variants")
        require(set(belongs)<=set(variants),"图片的变体未在商品中登记")
        require(not variants or belongs,"有变体时请逐图指定适用变体")
        variant=" / ".join(belongs)
        alt={lang:clean(item["alt"].get(lang),"alt-"+lang,125) for lang in languages}
        ext={"PNG":"png","JPEG":"jpg","WEBP":"webp"}[info["format"]]
        file=f"{handle}/images/{handle}-{n:02d}-{slot}.{ext}"
        out=folder/file
        out.parent.mkdir(exist_ok=True)
        shutil.copyfile(src,out)
        if info["width"]!=info["height"] and p.get("square",True):
            notes.append(f"第 {n} 张为非方图，请确认裁切效果。")
        media.append([handle,n,file,variant,usage,info["width"],info["height"]]+[alt[k] for k in languages])
        photos.append({"file":file,"alt":alt,"variant":variant})
    if len(photos)!=expect:
        notes.append(f"本款计划 {expect} 张，已收录 {len(photos)} 张。")
    if variants:
        (dest/"variants.txt").write_text("\n".join(variants)+"\n",encoding="utf-8")
        for v in variants:
            if expect and not any(v in item.get("variants",[]) for item in p.get("images",[])):
                notes.append(f"{v} 尚无对应图片。")
    return {"handle":handle,"copy":copies,"images":photos,"notes":notes}


def build(source, output):
    source=source.resolve()
    output=output.absolute()
    archive=Path(str(output)+".zip")
    require(not output.exists() and not archive.exists() and not output.is_symlink() and not archive.is_symlink(),
            "输出位置已存在，请使用新版本名")
    spec=read_json(source)
    languages=spec.get("languages",["zh","en"])
    require(languages in (["zh","en"],["zh"],["en"]),"languages 应为 zh、en 或两者")
    require(isinstance(spec["products"],list) and spec["products"], "products 不能为空")
    fields=[["Handle","Language","Title","Short","HTML","SEO title","Meta description"]]
    media=[["Handle","Position","Filename","Variant / SKU","Origin","Width","Height"]+
           ["ALT "+lang for lang in languages]]
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent,prefix=".shopify-") as scratch:
        folder=Path(scratch)/"bundle"
        folder.mkdir()
        batch=[main_product(p,source.parent,folder,languages,fields,media) for p in spec["products"]]
        table(folder/"content-review.csv",fields)
        table(folder/"media-review.csv",media)
        (folder/"index.html").write_text(render(batch),encoding="utf-8")
        review=["上新素材核对","本包仅供预览与复制，未发布。两份 CSV 为校对表，不能直接作为 Shopify 商品或翻译导入表。",
                "description 文件为可复制的商品正文。两种语言共用一条商品记录与一套图库。"]
        for p in batch:
            review.extend(["",p["handle"]+f" · {len(p['images'])} 张图",*p["notes"]])
        (folder/"review.txt").write_text("\n".join(review)+"\n",encoding="utf-8")
        zfile=Path(scratch)/"bundle.zip"
        with zipfile.ZipFile(zfile,"x",zipfile.ZIP_DEFLATED) as z:
            for f in sorted(folder.rglob("*")):
                if f.is_file():
                    z.write(f,f.relative_to(folder))
        with zipfile.ZipFile(zfile) as z:
            require(z.testzip() is None and "index.html" in z.namelist(),"归档检查未通过")
        folder.rename(output)
        zfile.rename(archive)
    return {"preview":str(output/"index.html"),"zip":str(archive),"products":len(batch),
            "images":len(media)-1,"notes":{p["handle"]:p["notes"] for p in batch if p["notes"]}}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    try:
        print(json.dumps(build(args.manifest,args.output),ensure_ascii=False,indent=2))
    except (ValueError,KeyError,OSError,TypeError,AttributeError) as exc:
        parser.exit(1,f"检查清单失败：{exc}\n")
