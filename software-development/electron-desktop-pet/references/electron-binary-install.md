# Electron 二进制文件安装（国内网络特殊情况）

## 问题特征
`npm install` 完成后，运行 `npx electron` 或 `npm start` 报错：
```
Downloading Electron binary...
TypeError: fetch failed
```
或 `path.txt` 相关的 ENOENT 错误。

## 原因
npm 安装的 `electron` 包包含 JS 壳，真正的 Electron 二进制文件需要在安装时从 GitHub Releases 下载。国内访问 GitHub 不稳定导致下载失败。

## 解决方案

### 方法一：镜像环境变量（推荐）
```powershell
# PowerShell 中设置
$env:ELECTRON_MIRROR="https://npmmirror.com/mirrors/electron/"

# 然后重装
Remove-Item -Recurse -Force node_modules
npm install
```

### 方法二：手动下载 binary
```powershell
# 1. 查看项目依赖的 Electron 版本
# 从 package.json 的 devDependencies.electron 获取

# 2. 从镜像下载对应版本的 Windows zip
curl -o electron.zip https://npmmirror.com/mirrors/electron/42.2.0/electron-v42.2.0-win32-x64.zip

# 3. 解压到 dist 目录（覆盖）
Expand-Archive electron.zip -DestinationPath node_modules/electron/dist/ -Force

# 4. 写入 path.txt（⚠️ 关键！不加换行符）
[System.IO.File]::WriteAllText("$pwd\node_modules\electron\path.txt", "electron.exe")

# 5. 启动
npm start
```

## ⚠️ path.txt 写入注意事项

Electron 的 `getElectronPath()` 函数这样解析路径：
```js
const fullPath = path.join(__dirname, 'dist', executablePath);
```
其中 `executablePath` 来自 `path.txt`。因为代码已经硬编码了 `'dist'` 目录，**path.txt 只需要写 `electron.exe`**，不要写 `dist/electron.exe`。

### PowerShell 写入方式对比

| 方式 | 结果 | 评价 |
|------|------|------|
| `Out-File path.txt` | 追加 `\r\n`，文件名变 `electron.exe\r\n` | ❌ 报 ENOENT |
| `Set-Content -NoNewline` | 不带换行 | ✅ 可用 |
| `[System.IO.File]::WriteAllText(path, text)` | 纯文本，无多余字符 | ✅ 最可靠 |

## 验证二进制是否就位
`node_modules/electron/dist/` 目录下应有：
- `electron.exe`（~200MB+）
- `resources/`、`locales/` 等子目录
- 总大小约 200-300MB
