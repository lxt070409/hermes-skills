# 桌宠项目版本恢复 / 里程碑回溯

## 适用场景

用户要求 "回到第 X 步的状态"、"还原到之前某个版本"、"恢复之前的某个功能组合"。项目经历了多次迭代，当前文件状态与用户期望的版本不符。

## 核心方法：session_search 重建

不要尝试从零编写代码——先用 `session_search` 回溯对话记录，找出每个里程碑的具体状态（有哪些功能、每个文件的代码结构）。

### 搜索关键词策略

- 按功能关键词：`desktop pet`, `桌宠`, `electron 透明窗口`, `爻光`, `chat-send`
- 按时间/关键词组合：`winpos 完成`, `step 7`, `对话功能`
- 关联项目路径：`~/ai-desktop-pet/`, `C:\Users\*\Desktop\ai-desktop-pet`

### 从 session 摘要中提取的信息

Session 摘要通常包含：
- **功能清单** — 当前版本实现了哪些功能、哪些被移除了
- **关键代码片段** — 如 `ipcMain.handle('chat-send', ...)` 的函数签名、参数、错误处理
- **配置文件结构** — `config.json` 的字段（apiKey/model/endpoint/systemPrompt）
- **CSS 状态** — 气泡是否隐藏、panel 样式
- **文件清单** — 哪些文件存在、哪些被删了

### 重构策略

1. **从摘要中的功能清单反推代码**：如果一个摘要说 "实现了 chat-send IPC handler，调用 DeepSeek API，model: deepseek-v4-flash"，那么代码结构就是 `ipcMain.handle('chat-send', async (event, messages) => { ... fetch(...)... })`
2. **参考现有 skills 中的代码模板**：`desktop-pets` 和 `electron-desktop-pet` 都有完整的代码节，可以直接复用或微调
3. **确认两个模式的选择**：
   - **嵌入聊天面板**（overlay panel）：对话面板作为宠物窗口内部的全屏覆盖，展开窗口尺寸（如 200x200 → 360x520），关闭时恢复
   - **独立聊天窗口**（separate window）：在桌面底部打开第二个 BrowserWindow，不改变宠物窗口尺寸
4. **恢复 config.json 时要保留配置结构但留空 apiKey** — 用户会自己填

## WSL ←→ Windows 同步

项目在 WSL 中开发，在 Windows 上运行（因为 Electron 需要图形界面）。

### 同步命令模板

```bash
# 1. 创建目录结构（Windows 端已清空时）
mkdir -p /mnt/c/Users/<username>/Desktop/ai-desktop-pet/renderer/assets

# 2. 复制核心文件
cp ~/ai-desktop-pet/main.js /mnt/c/Users/<username>/Desktop/ai-desktop-pet/main.js
cp ~/ai-desktop-pet/preload.js /mnt/c/Users/<username>/Desktop/ai-desktop-pet/preload.js
cp ~/ai-desktop-pet/config.json /mnt/c/Users/<username>/Desktop/ai-desktop-pet/config.json
cp ~/ai-desktop-pet/package.json /mnt/c/Users/<username>/Desktop/ai-desktop-pet/package.json
cp ~/ai-desktop-pet/package-lock.json /mnt/c/Users/<username>/Desktop/ai-desktop-pet/package-lock.json
cp ~/ai-desktop-pet/renderer/pet.js /mnt/c/Users/<username>/Desktop/ai-desktop-pet/renderer/pet.js
cp ~/ai-desktop-pet/renderer/style.css /mnt/c/Users/<username>/Desktop/ai-desktop-pet/renderer/style.css
cp ~/ai-desktop-pet/renderer/index.html /mnt/c/Users/<username>/Desktop/ai-desktop-pet/renderer/index.html
cp ~/ai-desktop-pet/renderer/assets/yaoguang.png /mnt/c/Users/<username>/Desktop/ai-desktop-pet/renderer/assets/yaoguang.png
```

### 验证同步

```bash
ls -lhR /mnt/c/Users/<username>/Desktop/ai-desktop-pet/ --ignore=node_modules --ignore=*.zip
```

确认文件大小和修改时间与 WSL 端一致。

## 常见陷阱

### 1. WSL 和 Windows 端不同步
- 用户从 Windows 启动，但你修改了 WSL 的文件 → 用户看不到改动
- **每次修改后立即同步到 Windows 端**

### 2. Electron DLL 被锁定
- 如果之前在 Windows 上启动过桌宠，`electron.exe` 进程可能残留
- 删除 `node_modules/` 时遇到 "Access is denied" → 需要在任务管理器中结束 Electron 进程
- 注意：`node_modules/electron/dist/` 下的 DLL 和 exe 在进程未退出时无法删除

### 3. config.json 的结构演变
- 早期版本：`{ "name": "爻光", "api": { ... }, "systemPrompt": "..." }`
- 重建后的无对话版本：`{ "name": "爻光", "greeting": "Hi~" }`
- 恢复时确保还原正确的结构
