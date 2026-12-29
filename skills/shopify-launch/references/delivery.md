# 交付与续做

整套交付时，由助手把同款的最终文案和已核对的商品图写入一份清单，再执行一次打包。脚本仅整理文件和校验结构。它不会生成商品图、撰写文案或访问店铺。

## 私有工作目录

在本次工作区的 `work/` 下新建独立批次目录。将真实成图复制到该批次的 `ready/`，只包括已查看并与实拍对照的文件。把下面结构的 `manifest.json` 写在批次目录内，不让用户填。示例为精简的一张图，仅用于说明数据格式。整套按实际图位逐个填写，默认 `expected` 为 7，图位仍有缺失时不要把计划数改小来隐藏。

```json
{
  "languages": ["zh", "en"],
  "products": [{
    "handle": "cove-pencil-case",
    "variants": ["CV-NV · Navy"],
    "expected": 1,
    "notes": ["未提供内衬材质，正文已省略。"],
    "copy": {
      "zh": {
        "title": "Cove 海军蓝棉帆布笔袋",
        "short": "把常用的笔收进一个拉链袋里，换包时可以一起拿走。",
        "body": ["袋身长 20 厘米，宽 8 厘米。挑选时请留意笔的长度。"],
        "benefits": ["拉链开口，合上后文具不容易散落。"],
        "specs": [["外层","棉帆布"],["尺寸","20 × 8 cm"]],
        "faq": [["包含文具吗？","仅含一个笔袋，不含文具。"]],
        "seo_title": "Cove 海军蓝棉帆布拉链笔袋",
        "meta": "Cove 海军蓝笔袋采用棉帆布外层与拉链开口，袋身尺寸为 20 × 8 cm，单只装，不含文具。"
      },
      "en": {
        "title": "Cove Navy Cotton Canvas Pencil Case",
        "short": "Keep your everyday pens in one zipped case so they’re easy to move between bags.",
        "body": ["The case measures 20 × 8 cm. Check the length of longer pens before you order."],
        "benefits": ["Zip the case closed to keep loose stationery together."],
        "specs": [["Outer fabric","Cotton canvas"],["Dimensions","20 × 8 cm"]],
        "faq": [["Is stationery included?","You get one pencil case. Stationery is not included."]],
        "seo_title": "Cove Navy Cotton Canvas Pencil Case with Zip",
        "meta": "A navy pencil case with a cotton canvas outer and zip closure. The case measures 20 × 8 cm. Stationery is not included."
      }
    },
    "images": [{
      "file": "ready/cove.png",
      "slot": "hero",
      "variants": ["CV-NV · Navy"],
      "origin": "original",
      "checked": true,
      "alt": {"zh": "海军蓝 Cove 笔袋正面，顶部为拉链开口", "en": "Front of the navy Cove pencil case with a zip at the top"}
    }]
  }]
}
```

- 同一商品两版使用同一个 handle。新商品用唯一的小写英文短横线名称。已有商品保持原 handle，如格式无法适配则手工整理该款，不为了脚本需要改线上名称。多款继续添加到 `products`。明确只要单语时设 `["en"]` 或 `["zh"]`，同步调整 copy 和 alt。用户另指定其他语种时按需直接制作。
- `copy` 填纯文本，脚本自动转义生成 HTML。缺少依据的 body、benefits、specs、faq 可用空数组。两种语言的卖点、规格、问答逐一对齐。脚本检查条数和长度，助手核对含义。默认 SEO 标题、元描述与 ALT 分别不超过 70、160、125 字符。过长就自然改写，不硬截断。
- `variants` 填真实 SKU 或可识别的款色说明，不知道就留空数组。每图列出实际适用的已登记变体，通用图可以有多个。按最终展示顺序列图。slot 为小写英数字与短横线。origin 分别用 original、edited、generated 标明采用原照、编辑原照或新生成。仅合格图片写 checked 为 true。使用 PNG、JPEG 或 WebP，文件路径相对清单且不能越出目录。若指定非方图，可设商品级 `"square": false`。失败、缺少或无法保存的图片不列在 images 中，原因单列 notes。没有图片则用空数组，不虚构图名。仅文案时 expected 设 0。
- notes 只给卖家看，不含本地路径、私人信息或外链。商品参数以已确认信息为准，示例中的内容绝不作为实际商品事实。

## 执行

```bash
python3 -B "/本技能实际目录/scripts/assemble.py" "/本次批次目录/manifest.json" "/本次输出目录/shopify-v1"
```

从加载的 SKILL.md 推导实际技能目录。使用 Python 3.10+，优先 Codex 自带运行环境。若系统 Python 过旧，检查当前可用运行环境及 `~/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3`。无需安装额外包。返回错误时修复清单重新执行，已有结果用新版本名。

- `index.html` 供本地预览，测试语言、商品、图库切换与复制按钮（含当前图片的 ALT）。HTML 正文独立于预览外壳。
- 每款目录的 `fields-zh.txt`、`fields-en.txt` 提供页面及搜索字段，`description-zh.html`、`description-en.html` 只含商品正文。选用店铺主要语言后，把另一版作为同一产品的翻译。图库在 `images/`。
- `content-review.csv` 和 `media-review.csv` 用于字段及图片、变体、ALT 校对，`review.txt` 是卖家核对项。这些文件不作 Shopify 商品导入模板。若另行要求平台导入文件，再依店铺导出模板处理，不用本地图片路径冒充线上链接。
- 同名 ZIP 供下载，解压后打开首页。只打包清单中的成品与整理后的字段。不要把工作目录、原始对话或供应商资料一并压入。已核验的原照若本身作为成品选用，可用其副本。
