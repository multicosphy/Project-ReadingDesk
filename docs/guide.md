# 用一份 TXT 建起阅读书库

这次先不接 Zotero。我们读一份虚构的试验记录，写一条能回到原文的笔记，最后从 `Home.md` 找回它。下文命令都在 `desk.py` 所在的目录运行，需要 Python 3.10 或更新版本。

## 1. 建一个空书库

```sh
python -X utf8 desk.py init ../reading-practice
```

`../reading-practice` 是源码目录旁边的新目录。它不能已经存在，父目录则须存在。初始化后会看到：

```text
reading-practice/
  .readingdesk.json   书库格式和可选的 Zotero 标签
  Home.md             待阅队列和按问题组织的笔记索引
  Inbox/
    papers/           论文
    books/            书籍
    articles/         文章与专题
  Drafts/             可编辑的 JSON 草稿
  Notes/              已收录的 Markdown 笔记
```

用文本编辑器新建 `../reading-practice/Inbox/articles/wick-trial.txt`，以 UTF-8 保存下面三行，不要加标题或空行：

```text
Two trays were filled with the same amount of water.
The cotton wick stayed damp for six hours.
The paper wick dried after two hours.
```

## 2. 先预览，再找原文

```sh
python -X utf8 desk.py scan ../reading-practice --dry-run
python -X utf8 desk.py scan ../reading-practice
```

两条命令都会列出 `wick-trial`，行首是 12 位材料标识。第一条只在终端预览队列，不改 `Home.md`；第二条才刷新首页。把下面命令中的 `SOURCE_ID` 换成这个标识。打开 `Home.md` 也能看到它。

```sh
python -X utf8 desk.py read ../reading-practice SOURCE_ID --list
python -X utf8 desk.py read ../reading-practice SOURCE_ID --file 1 --start 2 --count 2
```

第一条列出原件编号和相对路径。第二条只读预览第 1 份原件的第 2、3 条提取结果，这里会显示 `[L2]` 和 `[L3]`。`--start` 数的是提取结果，不是原文件行号；如果中间有空行，两者就会错开。填写出处时照抄方括号里的位置，不带方括号。

## 3. 写草稿并收录

```sh
python -X utf8 desk.py draft ../reading-practice SOURCE_ID
```

打开命令打印的 `Drafts/<文件名>.json`，路径相对于书库。保留开头的 `source`、`version` 和 `previous` 三行及其逗号。再从 `"title"` 那行起替换到文件末尾，保存为 UTF-8：

```json
  "title": "两种灯芯的保湿时间",
  "question": "哪种灯芯在这次试验里保持湿润更久？",
  "body": "棉芯保持湿润六小时，纸芯两小时后变干。这是一次试验的记录，不能据此判断换了条件是否还会得到同样结果。",
  "evidence": [
    {
      "file": 1,
      "location": "L2",
      "claim": "棉芯保持湿润六小时。",
      "quote": "The cotton wick stayed damp for six hours."
    },
    {
      "file": 1,
      "location": "L3",
      "claim": "纸芯两小时后变干。",
      "quote": "The paper wick dried after two hours."
    }
  ],
  "complete": true,
  "next": ""
}
```

上面是草稿的后半段，不是一个独立 JSON 文件。`source` 是材料的相对路径或 Zotero 条目标识，`version` 记录创建草稿时的材料版本，`previous` 指向同一材料上次收录的笔记序号，第一次是 `0`。材料更新或有了新笔记后，重新运行 `draft`，把还能用的正文和出处抄到新草稿，不要把这三个字段从旧稿搬过去。

`question` 是以后找这篇笔记时会用到的问题。每条出处的 `file` 对应 `read --list` 的编号，`location` 填程序显示的位置，`quote` 填该处连续的原文，最多 200 字符。程序只核对短引是否出现，不判断 `claim` 能否从原文得出。正文可以用 Markdown；在 JSON 字符串里用 `\n` 换行。还要继续读时，把 `complete` 改为 `false`，并在 `next` 写一句具体的续读提示。

```sh
python -X utf8 desk.py publish ../reading-practice SOURCE_ID
python -X utf8 desk.py check ../reading-practice
```

`publish` 是收录到本地，不是上传。第一次成功后会生成 `Notes/0001 两种灯芯的保湿时间.md`，首页会按刚才的问题列出笔记。`check` 应报告索引一致、1 篇笔记、0 项待阅或待续。打开笔记可以看到两条出处，点原件链接打开 TXT，再按 `L2`、`L3` 找原文。`check` 不写文件，也不会重新核对旧笔记的每条短引。

材料标识跟着相对路径走，不随原件内容变化。保留路径、更新内容后，`scan` 会把材料标为「来源已更新」。续读或更新后再次收录会生成一个新序号，并链接到上次的笔记，不覆盖旧笔记。程序不保存原件快照；要回查旧版原文，替换前先单独备份。

## 4. 迁入自己的材料

先在源码外另建空书库。从已有库挑一小批能在本机处理的材料，复制进去，先跑 `scan --dry-run` 核对清单。不要把整个旧库、附件目录或导出包交给工具或 AI，也不要把旧笔记直接堆进 `Notes/`。可把选出的旧 Markdown 当作 `Inbox/` 中的材料，或者把其中要保留的段落整理进新草稿。

一个文件可以直接放在 `Inbox` 的分类目录下。一组材料用一层文件夹，例如 `Inbox/books/field-notes/`，把需要一起读的原件平放在里面，不再嵌套。组内原件按文件名排序，用 `read --list` 核对编号。重命名材料或移动到另一类会改变它的来源标识；原路径上的旧笔记不会自动迁过去。

| 原件 | 出处怎么填 |
| --- | --- |
| TXT、Markdown | `L2` 这类原文件行号。空行不单独显示，也不改变后面行的原始编号。Markdown 按文本读，不按渲染后的页面计行。 |
| HTML、HTM | `HTML body`，没有源码行号。短引按提取后的正文填，空白会被合并；不会运行脚本或加载网页资源。 |
| EPUB | `EPUB spine 3` 这类阅读顺序位置，不是电子书阅读器显示的页码。用 `read` 给出的编号。 |
| 本地 PDF | `PDF p.3` 这种从文件第一页数起的页码，不是纸面印刷页码。提取文字需要同一 Python 环境中的可选依赖 `pypdf`；其他格式无需装它。 |

看到「未提取到文字」就打开原页看图或核对版面。程序不做 OCR，空页提示不能作为短引。扫描件若需要本地短引，可以自行整理一份有授权的 UTF-8 文本作为另一份原件，标明原页，并在草稿里引用它实际显示的位置。

## 5. 用 Zotero 标签选一批条目

打开 Zotero 桌面端，在 Settings → Advanced 勾选 **Allow other applications on this computer to communicate with Zotero**，并保持 Zotero 运行。给想读的顶层书目条目加同一个标签，例如 `desk-trial`，不要只给附件打标签。用另一个新目录试跑：

```sh
python -X utf8 desk.py init ../reading-zotero --tag desk-trial
python -X utf8 desk.py scan ../reading-zotero --dry-run
python -X utf8 desk.py scan ../reading-zotero
python -X utf8 desk.py read ../reading-zotero SOURCE_ID --list
python -X utf8 desk.py draft ../reading-zotero SOURCE_ID
```

ReadingDesk 只从本机个人库挑指定标签的顶层条目，再查这些条目的附件元数据。它不读取附件正文、笔记或批注，也不向 Zotero 写入。编号 `1` 是条目链接，后面有列出的话才是 PDF 附件链接。对照 `read --list` 选中实际阅读的 PDF 编号，在 Zotero 打开附件，从文件第一页数起定位。比如清单里第 2 项是 PDF，而证据在文件第 7 页，草稿用 `"file": 2`、`"location": "PDF p.7"`、`"quote": ""`，再填写你人工核对过的 `claim`。按前面的步骤填写其余字段，用同一个书库路径运行 `publish` 和 `check`。笔记里的 PDF 链接会带页码，出处标为「人工定位」。

本地 API 的读取不需要密钥。标签仅限制 ReadingDesk 的读取范围，不限制其他本机应用；不要把本地端口转发出去。不需要连接时，可以关闭 Zotero 的这项设置。详见 [Zotero Local API 官方说明](https://www.zotero.org/support/dev/web_api/v3/local_api)。

## 保留历史与排查问题

- **搬迁已有的 ReadingDesk 书库。** 先备份，再整目录复制到源码外的新位置，保留隐藏的 `.readingdesk.json`、`Inbox/` 相对路径、`Drafts/`、`Notes/` 和 `Home.md`。先对副本运行 `check`，必要时 `scan` 后再检查。Zotero 原件不在这份备份里；换机后还应核对标签、条目与附件链接。
- **`Notes/` 报属性或序号错误。** 保留收录时生成的文件名，以及文件开头由两行 `---` 围住的属性区（frontmatter）。属性按 `键: JSON 值` 书写，字符串保留双引号，`sequence` 是不带引号的整数。不要删历史、重排编号，也不要让编辑器把属性改写成另一种 YAML 格式。优先从备份找回原件和笔记。
- **`Home.md` 提示有手动修改。** 首页有生成内容校验，普通刷新不会覆盖它。把手改的首页另存并移出书库原位置，再运行 `scan` 重建。日常用 `scan --dry-run` 或 `read` 预览，用 `check` 检查索引。
- **找不到当前草稿或短引。** 重新运行 `read --list`，核对原件编号、位置、文本和版本；如材料或上次笔记变了，重新运行 `draft`。`publish` 前后都可能刷新首页，看到「已收录」后先看 `Notes/`，不要看到后续索引报错就直接再收录一遍。
- **Zotero 没有条目或无法连接。** 检查客户端是否运行、本地 API 是否开启，以及标签是否一字不差地加在个人库的顶层条目上。缺少带标签的来源时，不要靠删除旧笔记去消除 `check` 报错。

用你信任且有权处理的文档和 Markdown。提取器不是安全沙箱，Markdown 查看器也可能加载远程图片或打开外部链接。真实书库、备份和终端输出留在本机，不要放进源码仓库或上传。ReadingDesk 不调用 AI；若改用 AI 帮读，它有自己的文件访问、上传和数据保留边界。本地阅读不代表把材料交给 AI 仍然是本地操作。只给它你审阅过且允许共享的片段。

周更和笔记风格见 [reading.md](reading.md)。给 AI 助手配套使用的说明见 [ReadingDesk Skill](../skills/reading-desk/SKILL.md)。
