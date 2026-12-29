# Shopify Listing Generator · Shopify 上新

给 Codex 发商品实拍图和参数，生成**简体中文和英文两版商品页**、一套共用商品图，以及可在浏览器离线打开的预览包。技能名为 `$shopify-launch`。

它在本地整理上新素材。无需提供 Shopify 账号或 API 密钥，也不会登录店铺、修改商品或自动发布。

[针织袜实拍案例](#knit-socks) · [安装](#install) · [第一次上新](#first-listing) · [查看交付文件](#files) · [常见问题](#faq) · [English](#english)

<a id="knit-socks"></a>
## 实际案例 · 从 1 张针织袜实拍到 7 张商品图

原图里只有**一只**袜子。卖家确认按**一双**出售后，AI 在白底主图中展示了完整的一双。

| 生成前 · 单只实拍 | 生成后 · 01 主图 |
| :---: | :---: |
| [![原始实拍，一只红色针织袜平放在浅色桌面上，带绿色搭带及圣诞树贴花](examples/knit-socks/original.jpg)](examples/knit-socks/original.jpg) | [![AI 生成的白底主图，两只红色针织袜上下平行排列](examples/knit-socks/preview/01-pair.webp)](examples/knit-socks/full/01-pair.png) |

**商品参数**　红色针织袜，毛线材质，有弹性。袜长 **24 cm**，单只净重 **50 g**，每份 **1 双（2 只）**。

### 其余 6 张 AI 生成图

| 02 · 全貌 | 03 · 居家 | 04 · 搭带 |
| :---: | :---: | :---: |
| [![单只红色针织袜斜放在米白色背景上](examples/knit-socks/preview/02-single.webp)](examples/knit-socks/full/02-single.png) | [![一双针织袜放在阳光下的圆木凳上](examples/knit-socks/preview/03-bedside.webp)](examples/knit-socks/full/03-bedside.png) | [![浅绿色针织搭带和袜口花边特写](examples/knit-socks/preview/04-instep-strap.webp)](examples/knit-socks/full/04-instep-strap.png) |
| **05 · 贴花** | **06 · 手持** | **07 · 节日** |
| [![袜尖的绿色圣诞树贴花与彩色圆饰](examples/knit-socks/preview/05-tree-applique.webp)](examples/knit-socks/full/05-tree-applique.png) | [![双手托起袜跟和袜尖，展示整只袜子的外形](examples/knit-socks/preview/06-in-hands.webp)](examples/knit-socks/full/06-in-hands.png) | [![深绿色背景上的一双红色针织袜，旁边有松枝和松果](examples/knit-socks/preview/07-holiday.webp)](examples/knit-socks/full/07-holiday.png) |

点击图片可查看大图，也可浏览 [原始实拍](examples/knit-socks/original.jpg) 和 [7 张完整 PNG（1254 × 1254）](examples/knit-socks/full)。

> **上架前核对**　7 张成图都根据同一张实拍生成，织纹、搭带和圆饰的位置可能与实物有差异。手持图仅展示外形，24 cm 指袜长，不能据此推算适穿鞋码。

<a id="install"></a>
## 安装到 Codex

**最简单的方式**是把下面这句话发给 Codex。

```text
请用 $skill-installer 从 https://github.com/Jeannie820/shopify-listing-generator/tree/main/skills/shopify-launch 安装完整的 shopify-launch 技能，并检查 SKILL.md、references 和 scripts 是否齐全。
```

安装完成后，在下一条消息中输入 `$shopify-launch` 即可点名使用。若技能列表尚未刷新，重新打开 Codex。

<details>
<summary>手动安装和运行环境</summary>

下载仓库 ZIP 并解压，把 [skills/shopify-launch](skills/shopify-launch) 整个目录复制到 Codex 的技能目录。默认路径为 `~/.codex/skills/shopify-launch/`。如果设置过 `CODEX_HOME`，请使用 `$CODEX_HOME/skills/shopify-launch/`。安装后检查 `SKILL.md` 是否直接在这个目录里。只复制一个 Markdown 文件会缺少预览和打包脚本。

- **文案与看图**需要能读取图片、文件的 Codex 会话。
- **生成或修改图片**需要会话提供图像工具。技能不附带模型，也不调用额外的第三方生图接口。
- **本地打包**需要 Python 3.10 或以上版本，标准库即可运行。Pillow 可选，用于更深入的图片解码和透明度检查。
- 商品图打包支持 PNG、JPEG 和 WebP。工具对单张文件的大小限制为 100 MiB。

本项目可独立使用，无需另装 Picvero、ec-visual 或 ecommerce-content。

</details>

<a id="first-listing"></a>
## 第一次上新

上传同款的正面、侧面和细节照，再把已有参数发到同一条消息里。能提供多少就写多少，无需填写表格。例如，上传一只笔袋的两张实拍后发送下面这段文字。

```text
Cove 拉链笔袋，海军蓝，SKU CV-NV。
外层是棉帆布，尺寸 20 × 8 cm，每包 1 个，不包含文具。
第一张是正面，第二张是拉链细节。防水性能没有测试过。
```

默认会按实拍和已确认参数完成整套素材，无需逐张确认。上例会保留尺寸和包装说明，省略未经验证的防水宣称。如果其他技能抢先响应，在消息开头加上 `$shopify-launch`。

| 每款交付 | 具体内容 |
| --- | --- |
| 双语商品页 | 商品标题、简短介绍、详细描述、3–5 条有依据的卖点、规格与包装、适用的常见问答 |
| 搜索展示 | 中英文 SEO 标题、元描述和一个共用的 URL handle 建议。已有商品保留原 handle |
| 商品图库 | 默认规划 7 张独立方图，依次展示主图、另一角度、使用场景、卖点、细节、大小或包装、品牌氛围 |
| 图片说明 | 英文文件名、顺序、对应变体、逐图中英文 ALT 替代文本 |
| 成品包 | 可切换语言和款式的离线 HTML 预览、可复制正文、两份校对表和 ZIP |

七张是**每款的默认计划**。同款多角度照片合并使用，颜色和尺寸按变体区分。两种语言共用图库，不会为每种语言或每个 SKU 重复生成七张。合格实拍可以直接复用。素材不足时会调整图位或少交，并列明原因。

### 常用指令

| 想做什么 | 附图后可以这样写 |
| --- | --- |
| 多款一起上新 | 图 1–3 是 A 款，图 4–6 是 B 款。分别做完整素材并按款整理。 |
| 只要英文文案 | 面向英国市场，仅写英式英语商品页和 SEO，不出图。 |
| 先看主图 | 先做一张白底主图，等我确认再继续，整套共 5 张。 |
| 修改已交付的内容 | 只把第 3 张换成书桌使用场景，同步更新中英文 ALT 和预览，保留其余图片。 |

<a id="files"></a>
## 拿到 ZIP 后怎么用

**解压整包后打开 `index.html`**，选择款式和语言。点击缩略图切换图片，点击主图放大。标题、描述 HTML、搜索字段和当前图片的 ALT 均可单独复制。保持图片目录和首页的相对位置。

| 文件 | 用途 |
| --- | --- |
| `<handle>/fields-zh.txt`、`fields-en.txt` | 复制商品标题、短介绍、搜索标题、元描述和 handle |
| `<handle>/description-zh.html`、`description-en.html` | 复制到商品描述的 HTML 编辑区。这里仅有正文，不含预览界面或内部备注 |
| `<handle>/images/`、`variants.txt` | 按顺序上传商品图，核对颜色和 SKU。仅登记了变体时才有变体文件 |
| `media-review.csv` | 按文件名查看顺序、适用变体、图片来源、像素尺寸和双语 ALT |
| `content-review.csv` | 逐行核对商品字段与语言版本，每款每种语言一行 |
| `review.txt` | 卖家核对项、缺失资料与需要补拍的角度 |

**两份 CSV 仅供校对，不能直接当作 Shopify 商品或翻译导入文件。** 将店铺的主要语言版本用于商品正文，另一版作为同一商品的翻译。仅复制对应的正文片段，避免把整个预览页粘贴进商店。

<a id="faq"></a>
## 常见问题

**只有参数、没有实拍图，能用吗？**

可以先写双语文案并列出补拍建议。没有实际成图就不会伪造图片或 ALT。若图像工具暂时不可用，会继续整理可用原照和文案。

**会自动补全缺失参数吗？**

不会凭外观推断材质、承重、成分、认证或效果。无法确认的信息留在卖家核对项中。上架前请对照实物检查图片中的颜色、标识、结构、配件和文字。

**为什么搜索标题比商品名短？**

两者分开撰写。默认打包时，SEO 标题、元描述和单图 ALT 的编辑上限分别为 70、160、125 个字符。这些限制不用于商品正文。

**素材会去哪里？**

Python 脚本在本机读写文件，预览无需联网。模型处理图片和文案时适用当前使用环境的数据处理设置。成品图可能沿用原照元数据，分享前请检查。ZIP 含卖家核对信息，适合内部交付。

## 维护与来源

- [技能入口](skills/shopify-launch/SKILL.md) · [文案规范](skills/shopify-launch/references/copy.md) · [图库规范](skills/shopify-launch/references/visuals.md)
- [交付清单与脚本用法](skills/shopify-launch/references/delivery.md) · [可选的本地运行记录](skills/shopify-launch/references/runtime.md)

日常使用无需手写 JSON。开发者可用 `scripts/assemble.py` 将清单和已核对图片打包。它只整理已有素材，不会独立调用模型。调试时请将工作目录与仓库分开，避免提交真实商品数据。内部记录工具 `runtime.py export` 会带上参考资料，不能直接作为面向客户的交付包。

本项目整合了 Picvero 的商品归类与本地归档、ec-visual 的视觉规划方法，以及 ecommerce-content 的文案工作流程。相关上游许可随技能保留，见 [Picvero 许可](skills/shopify-launch/LICENSE-picvero) 和 [ec-visual 许可](skills/shopify-launch/LICENSE-ec-visual)。

<a id="english"></a>
## English quick start

[See the before-and-after example](#knit-socks). One original photo shows a single red knit sock. The seller confirmed that the product is sold as a pair, so the first of seven AI-generated images shows both socks. Each sock is 24 cm long and weighs 50 g.

Install the [shopify-launch skill](skills/shopify-launch) in Codex. Upload product photos and verified specifications together, then use `$shopify-launch` if you want to select it explicitly. Label the photos by SKU when multiple variants appear.

By default, each product gets Simplified Chinese and English copy, SEO fields, one shared gallery of up to seven planned images, bilingual alt text, and a local preview. Image generation needs a compatible image tool. Python 3.10+ handles packaging. Unzip the bundle and open `index.html` to review and copy the fields. The CSV files are for review only. The skill never signs in to Shopify or publishes products.
