# PDF 读取速度瓶颈实战记录

> 来源：用户通过 QQ 发送了一份 16 页的 PPT PDF（JVM ClassFileReader 讲解），
> 用户先后问"为什么读PDF这么慢"和"怎么提高阅读PDF的速度"。

## 实测耗时（16页文字型PDF，~460KB）

| 操作 | 耗时 | 说明 |
|------|------|------|
| search_files /mnt/c | 超时(60s+) | WSL 下跨文件系统搜索整个 Windows 磁盘 |
| find 精确定位 | ~1s | `find /mnt/c/Users -maxdepth 5 -name "*.pdf"` |
| execute_code import fitz | 0.2s + 报错 | 沙箱没有 pymupdf |
| terminal python3 -c "fitz" 全量提取 | ~3s | 16页全读，含 from WSL to Windows |
| 如果先问范围再读 | <1s | 只读 1-3 页的话 <1s |

## 关键教训

1. **WSL 下的 search_files 不能用于 /mnt 根目录**。先用 find 限定 maxdepth。
2. **execute_code 没有 pymupdf**。即使 `pip list` 显示已安装，那是系统 Python 的，沙箱是独立环境。始终用 terminal。
3. **用户在意速度**。不要先做全量提取再问用户要看什么。
4. **缓存有效**。同一份文档短期内第二次询问，缓存可以省去全部解析时间。
