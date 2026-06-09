---
name: windows-game-troubleshooting
description: >-
  Troubleshoot Windows games from WSL — inspect mounted Windows drives
  (/mnt/c/, /mnt/d/, /mnt/e/, etc.), identify common game issues (Steam
  emulator misconfiguration, missing runtimes, wrong file structure), and give
  the user clear Windows-native launch instructions.
tags: [wsl, gaming, cracked-games, goldberg-emulator, steam-emulator, cross-platform]
---

# Windows Game Troubleshooting (from WSL)

This skill covers the class of task where a user has a Windows game on a
mounted NTFS drive (visible from WSL at `/mnt/X/`) and wants you to inspect,
diagnose, and fix issues from the Linux side. You **cannot launch Windows
executables** from WSL — everything you learn must be followed by actionable
instructions the user carries out on Windows.

## Trigger Conditions

Load this skill when the user mentions:
- A game path like `D:\...` or `E:\...` on Windows
- A popup / error / crash when launching a Windows game
- A game in `E:\`, `D:\`, or any mounted Windows drive
- They can't launch a game, get Steam errors, missing DLLs, or config problems
- Files with `steam_api64.dll`, `steamclient64.dll`, `steam_settings/` folder

## Step 1: Locate the Game Directory

Translate Windows paths to WSL mount points:
- `E:\Persona.5.Royal` → `/mnt/e/Persona.5.Royal/`
- `D:\Games\XXX` → `/mnt/d/Games/XXX/`

```bash
ls -la "/mnt/e/Persona.5.Royal/"   # confirm it exists
```

If the path has spaces, quote the WSL path properly.

## Step 2: Identify the Game Structure

Check for these telltale signs of a Steam-emulated (cracked) game:

| File / Folder | Indicates |
|---|---|
| `steam_settings/` folder | Goldberg / SSE Steam emulator |
| `steam_api64.dll` | Steam API (emulator hooks here) |
| `steamclient64.dll` | Steam client emulator |
| `install.vdf` | Steam install manifest |
| `userdata/` folder | Emulated user data / saves |
| `<GAME>.exe` | Main executable (check file size > 10MB) |

Also check for:
- `CPK/`, `bin/`, or `data/` folders (game assets)
- `.txt` readme files with setup instructions (often named 游戏使用说明.txt)
- `config.ini` or `settings/` folder for game config

```bash
ls -la "/mnt/e/GameName/"
```

## Step 3: Diagnose the Steam Emulator Config

Navigate to `steam_settings/` and inspect key files:

```bash
ls -la "/mnt/e/GameName/steam_settings/"
```

### Key config files to check:

| File | Expected Content | Purpose |
|---|---|---|
| `offline.txt` | **Empty** (or valid offline config) | Must exist and be empty for offline mode |
| `steam_appid.txt` | Valid Steam App ID (e.g. 1687950 for P5R) | Tells emulator which game |
| `force_language.txt` | e.g. `tchinese`, `schinese`, `english` | Game language |
| `force_account_name.txt` | Any string (e.g. `Player`) | Account name for saves |
| `force_steamid.txt` | Valid 17-digit Steam ID | Emulated Steam ID |

### Common Pitfall: offline.txt

The most frequent issue — `offline.txt` may contain instructional text
("Rename this to: offline.txt to pretend steam is running in offline mode.")
instead of being empty. The Goldberg emulator checks for **file existence**,
and some repacks ship with wrong content.

**Fix:**
```bash
echo -n "" > "/mnt/e/GameName/steam_settings/offline.txt"
```

## Step 4: Check for Other Common Issues

### Missing Visual C++ Redistributables
Many games need VC++ runtimes. Check the readme — if it mentions 运行库
(runtime libraries), tell the user to install:
- DirectX End-User Runtimes
- Microsoft Visual C++ 2015-2022 Redistributable (x64)

### Non-ASCII Path Warning
Classic advice from Chinese repacks: the game path should be pure ASCII.
If the path contains Chinese characters or special symbols, tell the user to
move the game folder to a simpler path (e.g. `E:\Persona5Royal\`).

### Blocked by Antivirus
Steam emulator DLLs (`steam_api64.dll`, `steamclient64.dll`) are often
flagged by antivirus. Tell the user to add the game folder to antivirus
exclusions.

## Step 5: Give Launch Instructions

Since you cannot run Windows executables from WSL, end with a clear
Windows-native instruction:

> 在 Windows 资源管理器里打开 `E:\Persona.5.Royal\`，双击 **P5R.exe** 即可。

If there's a launcher or different executable name, specify the exact one.

## Verification

After the user follows the instructions, ask:
- Did the game launch without the Steam popup?
- Any new error messages?

If the issue persists, check:
1. Does `steampipe` or Steam process need to be killed first? (Task Manager)
2. Is the game folder on the same drive as Windows user profile? (Some emulators have issues with external drives)
3. Does the game need admin privileges? (Right-click → Run as administrator)

## Pitfalls

- **Do NOT** try to launch Windows EXEs from WSL (`wine`, `wine64`, `./P5R.exe`). They won't work and waste time.
- **Do NOT** overwrite or delete files you don't understand (e.g. steam_api64.dll, CPK archives). Only touch config files you've verified.
- **CRITICAL**: Always check the content, not just the filename. The `offline.txt` may exist but contain wrong text. `cat` it to be sure.
- Some games have an external launcher (e.g. `Launcher.exe`) separate from the main game EXE. Check the readme.
- Save files are fragile — never delete or modify anything in `userdata/` without explicit user backup.
