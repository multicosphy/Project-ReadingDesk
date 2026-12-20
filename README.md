![ReadingDesk](docs/mast.png)

ReadingDesk 工作流把论文、书和文章的笔记按问题自动化整理在本地 Markdown 索引里，方便接着读，也方便快速回忆原文。

<p align="center">
  <strong>简体中文</strong> · <a href="README.en.md">English</a><br>
  <a href="docs/guide.md">使用指南</a> · <a href="docs/reading.md">阅读笔记</a> · <a href="skills/reading-desk/SKILL.md">Agent Skill</a> · <a href="https://github.com/multicosphy/Project-ReadingDesk/actions/workflows/check.yml">测试</a> · <a href="LICENSE">许可证</a>
</p>

![演示笔记排版：左侧是索引，右侧是笔记](docs/sample.png)

## 读一篇论文

“用了 Copilot，程序员就能节省 55.8% 的时间？”假如有人交了十次代码，每次都差一项测试没通过，他在这个平均数里吗？

[看这篇组会笔记](docs/copilot.md) · [看本地书库演示](https://github.com/multicosphy/Project-ReadingDesk/releases/tag/v0.2.0)

只想读眼前这篇，装 **Paper Reader** 就够了。在要使用它的项目里运行以下命令，需要 Node.js 和 npx。它只安装阅读指令，不需要 Python，也不改书库。

```sh
npx skills add multicosphy/Project-ReadingDesk --skill readingdesk-paper-reader -a codex
```

在新会话附上有权分享的原文，试着问：

> $readingdesk-paper-reader 帮我准备组会。表 2 的最后一列换了哪些条件？先让我自己解释系数为什么变了，等我回答后再对照表注纠正我。

只有摘要也能读，但没看到表格就不该替作者解释表里的数字。[查看阅读指令](skills/readingdesk-paper-reader/SKILL.md)

## 试用本地书库

[下载 ZIP](https://github.com/multicosphy/Project-ReadingDesk/archive/refs/heads/main.zip) 后解压，在有 `desk.py` 的目录打开终端。也可以克隆：

```sh
git clone https://github.com/multicosphy/Project-ReadingDesk.git
cd Project-ReadingDesk
```

用 Python 3.10 或以上版本运行，不用安装依赖：

```sh
python -X utf8 desk.py demo ../reading-demo
```

用 Markdown 编辑器预览 `../reading-demo/Home.md`，点开一篇笔记，再顺着出处链接找原文。不需要接入自己的资料，也不用装 Obsidian。

## 怎么用

- **跨学科材料阅读。** 复习时，可以串联起不同知识体系概念，看他们分别使用什么方法和表达。见[阅读笔记](docs/reading.md)。
- **读到一半，或等到下一版。** 记录下一次从哪一节接着读；来源有更新时，定期扫描会把它列回待阅栏目，旧笔记不会被覆盖。见[使用指南](docs/guide.md)。
- **核对出处。** 本地文件可以核对页码或行号处是否有那段短引，读取 PDF 文本需要可选依赖 `pypdf`。Zotero 只查询你指定标签的条目元数据，原文要在 Zotero 里核对。见[使用指南](docs/guide.md)。

## 让 Codex 帮忙管理书库

下面的 `reading-desk` 需要完整项目和已经初始化的书库。它和上面的 Paper Reader 可以分开用。脚本不调用模型，交给外部 AI 的内容仍受相应服务的隐私政策约束。

可以把 [ReadingDesk Skill](skills/reading-desk/SKILL.md) 交给 Codex，给它划定这次的阅读范围：

> 用 ReadingDesk Skill，只读我选中的这篇文章。作者用什么证据排除了其他解释？在对话里给我一份带出处的笔记，先不写入书库。
