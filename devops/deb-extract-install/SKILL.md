---
name: deb-extract-install
description: "在没有 sudo 权限的环境下，从 Ubuntu/Debian 软件源中提取 .deb 包，将二进制和共享库安装到用户目录。适用于受限服务器、容器、WSL 等环境。"
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [debian, apt, sudo-less, binary-install, devops]
    related_skills: [document-speed-reader, ocr-and-documents]
---

# DEB 提取安装技能 📦

> 在没有 sudo 权限的环境中，从 Debian 软件源下载 .deb 包并提取二进制文件到用户目录。

## 适用场景

- WSL 环境没有配置 passwordless sudo
- 服务器上没有 root 权限
- Docker 容器中缺少所需工具
- 不想污染系统级包管理

## 核心原理

`apt download` 命令可以在**没有 sudo 权限**的情况下下载 .deb 包到当前目录。然后使用 `dpkg-deb -x` 解压提取二进制和库文件，复制到 `~/.local/` 即可使用。

---

## 标准工作流

### Step 1: 下载 .deb 包

```bash
# 创建临时工作目录
mkdir -p /tmp/deb_install
cd /tmp/deb_install

# 下载需要的包（无需 sudo）
# 推荐使用 apt-get download -qq 代替 apt download，避免 WARNING 提示
apt-get download -qq <package-name>

# 一次下载多个
apt-get download -qq tesseract-ocr libtesseract5 libleptonica6
```

> 💡 **静默技巧**：`apt download` 有 WARNING 提示，推荐用 `apt-get download -qq`（完全静默）或 `apt download 2>/dev/null`（重定向 stderr）来清除。

### Step 2: 查找依赖

用 `apt list` 查找精确的包名：

```bash
apt list 2>/dev/null | grep <keyword>
```

常见库的包名对照：

| 库文件 | 搜索关键词 | 常见包名 |
|--------|-----------|---------|
| libjpeg.so.8 | libjpeg | libjpeg-turbo8 |
| libpng16.so.16 | libpng | libpng16-16t64 |
| libtiff.so.6 | libtiff | libtiff6 |
| libarchive.so.13 | libarchive | libarchive13t64 |
| libwebp.so.7 | libwebp | libwebp7 |
| libgomp.so.1 | libgomp | libgomp1 |
| zlib.so.1 | zlib1g | zlib1g |
| libgif.so.7 | libgif | libgif7 |
| libopenjp2.so.7 | libopenjp2 | libopenjp2-7 |
| libLerc.so.4 | liblerc | liblerc4 |
| libjbig.so.0 | libjbig | libjbig0 |
| libdeflate.so.0 | libdeflate | libdeflate0 |

### Step 3: 批量下载并提取依赖

```bash
cd /tmp/deb_install

# 检查缺失的共享库
export LD_LIBRARY_PATH="$HOME/.local/lib:$LD_LIBRARY_PATH"
ldd ~/.local/bin/<binary> 2>&1 | grep "not found"

# 下载所有缺失的依赖
apt-get download -qq libjpeg-turbo8 libpng16-16t64 libtiff6 libwebp7 \
            libgomp1 zlib1g libgif7 libopenjp2-7 liblerc4 \
            libjbig0 libdeflate0 2>&1 | tail -5
```

### Step 4: 解压并复制到用户目录

```bash
# 创建提取目录
mkdir -p /tmp/deb_extract
cd /tmp/deb_install

# 批量解压所有 deb 包
for deb in *.deb; do
    dpkg-deb -x "$deb" /tmp/deb_extract/
done

# 将二进制和共享库复制到用户目录
mkdir -p ~/.local/bin ~/.local/lib

# 复制二进制文件
cp /tmp/deb_extract/usr/bin/* ~/.local/bin/ 2>/dev/null

# 复制共享库
cp /tmp/deb_extract/usr/lib/x86_64-linux-gnu/*.so* ~/.local/lib/ 2>/dev/null
# 某些包可能使用不同路径
cp /tmp/deb_extract/usr/lib/*/lib*.so* ~/.local/lib/ 2>/dev/null

# 复制其他数据文件
cp -r /tmp/deb_extract/usr/share/<app>/* ~/.local/share/<app>/ 2>/dev/null
```

### Step 5: 设置环境变量

```bash
export PATH="$HOME/.local/bin:$PATH"
export LD_LIBRARY_PATH="$HOME/.local/lib:$LD_LIBRARY_PATH"
export <APP>_DATA="$HOME/.local/share/<app>"
```

建议将这些加入 `~/.bashrc` 或 `~/.profile` 以持久化。

---

## 完整示例：安装 Tesseract OCR

```bash
# 1. 下载主包和语言数据
cd /tmp && mkdir tess_install && cd tess_install
apt-get download -qq tesseract-ocr libtesseract5 libleptonica6
apt-get download -qq tesseract-ocr-chi-sim tesseract-ocr-eng

# 2. 下载全部依赖
apt-get download -qq libarchive13t64 libjpeg-turbo8 libpng16-16t64 \
            libtiff6 libwebp7 libgomp1 zlib1g libgif7 \
            libopenjp2-7 liblerc4 libjbig0 libdeflate0

# 3. 解压
mkdir -p extract
for deb in *.deb; do dpkg-deb -x "$deb" extract/; done

# 4. 安装到用户目录
mkdir -p ~/.local/bin ~/.local/lib ~/.local/share/tessdata
cp extract/usr/bin/tesseract ~/.local/bin/
cp extract/usr/lib/x86_64-linux-gnu/*.so* ~/.local/lib/
cp extract/usr/share/tesseract-ocr/5/tessdata/* ~/.local/share/tessdata/

# 5. 验证
export PATH="$HOME/.local/bin:$PATH"
export LD_LIBRARY_PATH="$HOME/.local/lib:$LD_LIBRARY_PATH"
export TESSDATA_PREFIX="$HOME/.local/share/tessdata"
tesseract --version
tesseract --list-langs
```

---

## 排查技巧

### 查找缺失的共享库

```bash
ldd ~/.local/bin/<binary> 2>&1 | grep "not found"
```

输出示例：
```
libfoo.so.1 => not found
libbar.so.2 => not found
```

### 查找对应的包名

```bash
# 搜索包含该库的包
apt list 2>/dev/null | grep "libfoo"
```

### 查看 .deb 包内容

```bash
# 列出包内的所有文件
dpkg-deb -c <package>.deb | grep "libfoo"
```

### 检查提取后的库路径

```bash
# 有些包将库放在非标准路径
dpkg-deb -c <package>.deb | grep "\.so"
```

---

## 注意事项

1. ⚠️ **版本兼容性**：提取的库版本需要与二进制匹配。尽量从同一发行版版本中下载。
2. ⚠️ **符号链接**：复制 `.so` 文件时注意同时复制符号链接（`*.so` → `*.so.X` → `*.so.X.Y.Z`）。用 `cp *.so*` 通配符可以一并复制。
3. ⚠️ **运行时配置**：某些程序需要特定的数据目录环境变量（如 `TESSDATA_PREFIX`），需额外设置。
4. ✅ **使用 `apt-get download -qq`**：比 `apt download` 更安静、更稳定，适合脚本中使用。
5. ✅ **无系统污染**：所有文件安装在用户目录，不影响系统包管理。
