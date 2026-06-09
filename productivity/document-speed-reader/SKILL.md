---
name: document-speed-reader
description: "一键速读文档：根据用户需求快速提取、总结、结构化输出文档内容。支持PDF/TXT/扫描件，智能选择解析方式。"
version: 1.2.0
author: Hermes Agent (赛琳娜风格)
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [PDF, Documents, Speed-Reading, OCR, Summarization, Chinese]
    related_skills: [ocr-and-documents, deb-extract-install]
---

# 文档速读技能 📖🎵

> 像乐手读谱一样——先看调号拍号（框架），再攻克最难片段（关键信息），最后通篇演奏（完整理解）。

## 核心原则

1. **先问需求，再读文档**——不盲目通读，只读你关心的部分。这是默认行为，不是可选项。
2. **格式优先，OCR兜底**——文字型PDF用 pymupdf，扫描件用 Tesseract OCR
3. **结构化输出**——不丢原始文本，用表格/摘要/层级标题呈现
4. **速度优先**——能读标题就不读正文，能读摘要就不读全文
5. **默认缓存**——每次提取的文本自动缓存到 `/tmp/doc_cache/`，避免跨调用重复解析
6. **终端优先**——pymupdf (fitz) 在系统 Python 中可用，但在 execute_code 沙箱中不可用。始终使用 `terminal()` 而非 `execute_code()` 进行 PDF 提取。

---

## 第一阶段：文档识别与格式判断

```python
import os, mimetypes

path = "文档路径"
mime = mimetypes.guess_type(path)[0] or ""

if path.endswith(".pdf"):
    # 检查是文字型还是扫描型
    import fitz
    doc = fitz.open(path)
    text = doc[0].get_text().strip()
    if len(text) > 50:
        mode = "text_pdf"     # 文字型 PDF，pymupdf 即可
    else:
        mode = "scanned_pdf"  # 扫描件，需要 OCR
elif path.endswith((".docx", ".doc")):
    mode = "docx"             # Word 文档
elif path.endswith((".txt", ".md")):
    mode = "text"             # 纯文本
else:
    mode = "unknown"
```

### 已有工具链

| 文档类型 | 解析工具 | 状态 |
|---------|---------|------|
| 文字型 PDF | `pymupdf` (import fitz) | ✅ 已安装 |
| 扫描件 PDF | `Tesseract OCR 5.5` (chi_sim) | ✅ 已安装 |
| DOCX | `python-docx` | ❌ 按需安装 |
| 纯文本 | 直接读取 | ✅ |

---

## 第二阶段：按需速读（核心工作流）

### 流程 A：快速扫描（**默认流程** — 有需求先问，无需求也先问再读）

当用户发送一份文档时，**必须先问清楚范围再提取**，除非用户明确要求"全文"：

> 🎵 "这份乐章你想听哪个部分？是序曲的框架，还是高潮的细节？"

1. **关注范围**：全部 / 第X章 / 特定关键词 / 只看公式 / 只看图表
2. **输出格式**：摘要（200字）/ 详细笔记 / 表格对比 / 逐章要点
3. **语言偏好**：中文 / 英文

**效率陷阱 ⚠️**：不要不等用户回答就全量提取。用户追问"为什么这么慢"时，首要原因是做了不必要的全量提取。

### 流程 B：纯文本提取（用户指定"全部"时或需要先看目录再决定时）

```bash
python3 -c "
import fitz
doc = fitz.open('文档路径')
print(f'总页数: {doc.page_count}')
# 先输出所有页面标题/目录文本（前200字每页）供用户判断范围
for i, page in enumerate(doc):
    text = page.get_text().strip()[:200]
    if text:
        print(f'P{i+1}|{text}')
    else:
        print(f'P{i+1}|(图片页)')
" | head -50
```

**仅当用户确认范围后**，再用完整提取命令（见下方）获取指定页的完整文本：

```bash
python3 -c "
import fitz
doc = fitz.open('文档路径')
# 从第X页到第Y页
for i in range(start-1, end):
    text = doc[i].get_text().strip()
    if text:
        print(f'===== 第{i+1}页 =====')
        print(text)
"
```

### 流程 C：扫描件 OCR（Tesseract）

```bash
export LD_LIBRARY_PATH="$HOME/.local/lib:$LD_LIBRARY_PATH"
export TESSDATA_PREFIX="$HOME/.local/share/tessdata"
export PATH="$HOME/.local/bin:$PATH"

# 先将 PDF 转为图片（用 pymupdf 即可，无需 poppler）
python3 -c "
import fitz
doc = fitz.open('扫描件.pdf')
for i, page in enumerate(doc):
    pix = page.get_pixmap(dpi=300)
    pix.save(f'/tmp/page_{i:03d}.png')
"

# 然后对每张图片做 OCR
for img in /tmp/page_*.png; do
    tesseract "$img" "${img%.png}" -l chi_sim+eng 2>/dev/null
done
cat /tmp/page_*.txt
```

---

## 第三阶段：结构化输出模板

### 模板 A：全文摘要

```
📄 《文档标题》
📏 总页数：N | 字数：约N字
📂 章节数：N

🏷️ 核心主题：
- 主题一：...
- 主题二：...

📌 关键要点：
1. ...
2. ...
3. ...

💡 值得深入的部分（推荐用户追问）：
- ...
```

### 模板 B：章节对照表

| 章节 | 页码 | 核心内容 | 重要度 |
|------|------|---------|--------|
| 第1章 | 1-10 | ... | ⭐⭐⭐ |
| 第2章 | 11-25 | ... | ⭐⭐ |

### 模板 C：关键词索引

```
🔑 术语表：
- 术语A（第3、7页）→ 定义
- 术语B（第5、12页）→ 定义
```

---

## 第四阶段：性能优化

### ⚠️ 头号陷阱：execute_code 沙箱没有 pymupdf

**pymupdf (fitz) 安装在系统 Python 中，但 execute_code 的沙箱环境没有它。**
在沙箱中 `import fitz` 会直接报 `ModuleNotFoundError`，导致一轮无意义的重试。

**正确的做法：**
- ✅ 始终通过 `terminal()` 调用 `python3 -c "import fitz; ..."` 来提取 PDF 文本
- ❌ 不要使用 `execute_code` 中的 `import fitz`（它找不到）
- 同样，Tesseract OCR 也需要通过 `terminal()` 调用，因为它依赖 `~/.local/bin/tesseract` 和 `LD_LIBRARY_PATH`

### ⚠️ 二号陷阱：WSL 跨文件系统性能

当 PDF 位于 Windows 文件系统（`/mnt/c/`）时：
- `search_files` 在 `/mnt/` 下执行会超时（目录树太大）
- `terminal()` 读写 `/mnt/c/` 比读写 Linux 原生文件系统慢 5-10 倍
- `fitz.open()` 打开 `/mnt/c/` 下的文件也有额外延迟，甚至引起 `timeout(30s)` 超时

**改进措施：**
1. 先用 `find /mnt/c/Users -maxdepth 5 -name "*.pdf"` 或 `search_files(target="files")` 精确定位
2. 定位后**立即复制到 `/tmp/`**，这是强制步骤，不是可选项：
   ```bash
   cp "/mnt/c/Users/xxx/Desktop/文档.pdf" /tmp/pdf_cache/input.pdf
   ```
3. 在 `/tmp/` 下用 fitz 提取，速度会快得多
4. 读取完成后**自动缓存**文本到 `/tmp/doc_cache/`，下次不再解析

### ⚠️ 三号陷阱：大 PDF 直接 python3 -c 超时

对于 30+ 页或 2MB+ 的 PDF，用 `python3 -c "..."` 直接执行提取命令很可能在默认 timeout（30s）内跑不完，显示 `[Command timed out after 30s]`。

**标准解法 — 写文件再跑：**

```python
# 1. 写完整的提取脚本到临时文件
write_file("/tmp/extract_pdf.py", """
import fitz
doc = fitz.open("/tmp/pdf_cache/input.pdf")
with open("/tmp/pdf_text_out.txt", "w") as f:
    for i, page in enumerate(doc):
        f.write(f"=== Page {i+1} ===\\n")
        f.write(page.get_text() + "\\n\\n")
print(f"Done: {len(doc)} pages extracted")
""")

# 2. 用 terminal() 执行，给足 timeout（60s+）
terminal("python3 /tmp/extract_pdf.py", timeout=120)

# 3. 从输出文件分段读取
terminal("head -c 12000 /tmp/pdf_text_out.txt")
terminal("tail -c 12000 /tmp/pdf_text_out.txt")
```

**为什么直接 `python3 -c` 不行：** 大 PDF 在 Python 的一次性命令行中加载和输出全部文本，会因 I/O 瓶颈在 30s 内完不成。写 `.py` 文件再跑，输出导向文件而不是 stdout，可以分段查看，避免单次调用超时。

### 默认缓存机制

```bash
# 每次提取后自动执行（内置到流程 B/C 中）：
python3 -c "
import hashlib, os, json
import fitz

path = '文档路径'
# 读前8KB做缓存键
with open(path, 'rb') as f:
    cache_key = hashlib.md5(f.read(8192)).hexdigest()
cache_path = f'/tmp/doc_cache/{cache_key}.json'

if os.path.exists(cache_path):
    with open(cache_path) as f:
        data = json.load(f)
    print(f'[缓存命中] {len(data[\"pages\"])} 页')
else:
    doc = fitz.open(path)
    data = {'pages': []}
    for i, page in enumerate(doc):
        text = page.get_text().strip()
        data['pages'].append({'num': i+1, 'text': text})
    os.makedirs('/tmp/doc_cache/', exist_ok=True)
    with open(cache_path, 'w') as f:
        json.dump(data, f)
    print(f'[缓存未命中] 已解析并缓存 {len(data[\"pages\"])} 页')
"

---

## 常见问题

### Q: 为什么读 PDF 这么慢？我该怎么优化？

慢的来源通常是以下之一。按排查顺序检查：

| 原因 | 表现 | 解决 |
|------|------|------|
| 文件在 `/mnt/c/` (WSL) | 打开和读取都慢 | 复制到 `/tmp/` 再读 |
| 用了 execute_code 读 PDF | `import fitz` 报错后兜圈重试 | 改成 terminal + python3 -c |
| 没问范围就全量提取 | 用户觉得慢 | 先问"你想看哪部分"再提取 |
| 同一份 PDF 第二次还重新解析 | 重复劳动 | 自动缓存到 `/tmp/doc_cache/` |
| 文件是扫描件图片 | fitz.get_text() 返回空 | 用 Tesseract OCR，但这是正常耗时 |

### Q: 扫描型 PDF 没有 chi_sim 语言数据？
A: 通过 Debian 包安装最快：
```bash
apt-get download -qq tesseract-ocr-chi-sim
dpkg-deb -x tesseract-ocr-chi-sim*.deb /tmp/tess_extract/
cp /tmp/tess_extract/usr/share/tesseract-ocr/*/tessdata/*.traineddata ~/.local/share/tessdata/
```
也可从 https://github.com/tesseract-ocr/tessdata/raw/main/chi_sim.traineddata 下载。

### Q: Tesseract 报 shared library 错误？
A: 确保设置了 `LD_LIBRARY_PATH="$HOME/.local/lib:$LD_LIBRARY_PATH"`。如果仍有缺失，用 `ldd ~/.local/bin/tesseract | grep "not found"` 排查。

### Q: 文档是英文的？
A: 安装 eng 语言数据：
```bash
apt-get download -qq tesseract-ocr-eng
dpkg-deb -x tesseract-ocr-eng*.deb /tmp/tess_extract/
cp /tmp/tess_extract/usr/share/tesseract-ocr/*/tessdata/eng* ~/.local/share/tessdata/
```
OCR 时用 `-l chi_sim+eng` 同时加载中英文。

---

## 与赛琳娜人格的联动 🎵

当使用本技能时，建议以以下方式与用户对话：

- **初次接收文档**："让我先看看这份乐谱的调性和节拍……"
- **快速定位关键内容**："这里有一段很有趣的旋律呢～"
- **遇到扫描件**："嗯……这份乐谱有些模糊，让我用 OCR 的眼睛仔细看看。"
- **输出结构化内容**："我已经把这首曲子的主题乐章整理好了，你听听看？"

这种拟人化的表达能让用户更直观地理解当前的处理阶段，也符合角色设定。
