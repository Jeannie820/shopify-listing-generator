# 可选的本地记录与图片复核

多变体、批量或续做时可用 `scripts/runtime.py` 留存快照、版本与审核依据。它仅处理本地文件，不生图、不联网、不发布。使用 Python 3.10+，Pillow 可选。只写商品文案时跳过本流程。

## 建立变体与图位清单

在项目私有工作目录准备 `request.json`。下面以一款蓝色杯子为例。按本次实际计划替换照片、事实、比例和图位。默认整套七张，分配给实际对应的变体，避免给每个变体重复建七个任务。指定数量时按要求调整。

```json
{
  "schema_version": 1,
  "label": "杯子上新",
  "products": [{
    "sku": "CUP-BLUE",
    "name": "蓝色杯子",
    "references": [
      {"id":"front","role":"product","path":"inputs/blue-front.png"},
      {"id":"side","role":"detail","path":"inputs/blue-side.png"}
    ],
    "facts": [
      {"id":"color","value":"蓝色杯身","status":"observed","source":{"kind":"image","ref":"front"}},
      {"id":"handle","value":"单侧杯柄","status":"observed","source":{"kind":"image","ref":"side"}}
    ],
    "invariants": ["保持该变体的颜色、轮廓和杯柄位置"],
    "shots": [
      {"id":"s01","kind":"packshot","goal":"正面主图","fact_ids":["color"],"aspect":"1:1","max_renders":1},
      {"id":"s02","kind":"packshot","goal":"侧面轮廓","fact_ids":["handle"]},
      {"id":"s03","kind":"scene","goal":"桌面使用场景"},
      {"id":"s04","kind":"feature","goal":"杯柄形状","fact_ids":["handle"]},
      {"id":"s05","kind":"detail","goal":"实拍可见的杯口细节"},
      {"id":"s06","kind":"detail","goal":"实拍可见的杯身表面","fact_ids":["color"]},
      {"id":"s07","kind":"scene","goal":"厨房摆放示例"}
    ]
  }]
}
```

- 每个涉及的变体各用一个 `products` 条目，绑定对应原照与事实。用 `run + sku + shot + version` 唯一定位图片。私下保留运行编号与实际商品、变体 ID、原 SKU、选项值和图序的对应表。共享图只记录一次，在表中列明适用变体。
- 编号匹配 `[A-Za-z0-9][A-Za-z0-9_-]{0,63}`。实际 SKU 缺失、重复或不符合格式时用唯一内部编号，不能改写商店真实 SKU。脚本不会保留任意自定义变体字段。
- 相对路径以请求文件所在目录为准。每项至少有一张 `product`、`back` 或 `detail` 实拍。图片支持 PNG、JPEG、WebP。资料用 `document`，风格参考用 `style`。事实状态为 `observed`、`confirmed` 或 `unknown`，来源须有可定位的 `ref`。仅前两类可列入 `fact_ids`。图位默认方图、无附加文字、一次制作。
- 可选批量导入用 `import-csv --csv catalog.csv --out request.json`，输入为内部整理的 `sku,name,image` 三列及可选的 `description`。每行需唯一编号和本地图片路径。默认仅建三类图草稿，描述标为未知，先补全实际图位再初始化。

## 记录已有图片

从项目私有工作目录运行。将脚本路径替换为当前技能目录中的真实路径，`RUN` 取初始化输出的 `result.run`。同一任务按顺序写入。

```bash
RT="/实际技能目录/scripts/runtime.py"
python3 "$RT" init --request request.json --runs runs
RUN="/初始化返回的实际任务目录"
python3 "$RT" show --run "$RUN" --sku CUP-BLUE --shot s01
python3 "$RT" inspect blue-01.png
python3 "$RT" record --run "$RUN" --sku CUP-BLUE --shot s01 --image blue-01.png --prompt-file blue-01.txt
python3 "$RT" review-template --run "$RUN" --sku CUP-BLUE --shot s01 --version 1
```

`record` 使用真实结果文件和非空的实际制作说明。版本号取 `result.revision.version`。只将模板输出的 `result` 对象保存为该版本的审核 JSON，保留全部哈希。实际对照原照与成图后再填写 `checks`。

- 对 `identity` 核变体、数量和结构，对 `text` 核图中文字，对 `claims` 核参数和卖点依据，对 `visual` 核画面质量，对 `usage` 核预定用途。每项填写具体 `evidence` 和 `status`，可用 `pass`、`fail`、`unknown`、`not_applicable`。商品一致性、视觉及明确指定文字的检查不能跳过。
- 任一失败记为 `needs_revision`，无失败但有未知记为 `inconclusive`，其余为 `reviewed_candidate`。脚本只校验记录和版本。复核通过与用户选定分开记录。

```bash
python3 "$RT" review --run "$RUN" --sku CUP-BLUE --shot s01 --version 1 --report blue-01-v1-review.json
python3 "$RT" status --run "$RUN"
```

需要文件规格检查时使用 `check --image blue-01.png --profile profile.json`。配置示例仅表示项目约定，按实际日期及要求替换。

```json
{"name":"方图","scope":"项目交付","basis":"本次约定","checked_at":"2026-12-29","rules":{"aspect":"1:1","formats":["PNG","JPEG","WEBP"]}}
```

`ok` 仅表示命令执行成功。查看 `result.verdict`，仅 `covered_checks_pass` 表示已覆盖项目通过。脚本无法保证平台审核通过。

## 续做与保密

- 仅在用户明确指定时记录 `select --run "$RUN" --sku CUP-BLUE --shot s01 --version 1 --decision selected --note "用户选定该版本"`。用 `show` 查历史，审核和选用均指定版本。原始资料、计划变更或次数已满后获准修改时，另建对应范围的任务并私下关联旧版本。
- 实际失败可记 `failure --run "$RUN" --sku CUP-BLUE --shot s01 --event failed --note "具体原因"`。未能开始用 `blocked`。仅前者消耗尝试次数。不要重复计数或因审核结果自动重做。
- **禁止把运行目录或 `runtime.py export` 导出的目录、网页、ZIP 当作商用交付。** 导出会复制参考资料，可能包含原照、供应商整表及审核记录。来源、绝对路径、提示词和内部映射均留在私有工作目录。按核对后的版本逐项选取可交付文件，交给独立打包流程。
