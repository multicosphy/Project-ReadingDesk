![ReadingDesk](docs/mast.png)

ReadingDesk 工作流把论文、书和文章的笔记按问题自动化整理在本地 Markdown 索引里，方便接着读，也方便快速回忆原文。

<p align="center">
  <strong>简体中文</strong> · <a href="README.en.md">English</a><br>
  <a href="docs/guide.md">使用指南</a> · <a href="docs/reading.md">阅读笔记</a> · <a href="skills/reading-desk/SKILL.md">Agent Skill</a> · <a href="https://github.com/multicosphy/Project-ReadingDesk/actions/workflows/check.yml">测试</a> · <a href="LICENSE">许可证</a>
</p>

![演示笔记排版：左侧是索引，右侧是笔记](docs/sample.png)

## 试读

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

## 让 Codex 帮忙读

可以把 [ReadingDesk Skill](skills/reading-desk/SKILL.md) 交给 Codex，给它划定这次的阅读范围：

> 用 ReadingDesk Skill，只读我选中的这篇文章。作者用什么证据排除了其他解释？在对话里给我一份带出处的笔记，先不写入书库。
