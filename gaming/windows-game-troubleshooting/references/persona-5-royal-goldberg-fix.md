# Persona 5 Royal — Goldberg Steam Emulator Fix

## Symptom
Launching `P5R.exe` shows a Steam popup:
> "第一次启动请登录「线上模式」。"  
> "选择右上角的 [Steam]，接着选择 [Go Online]..."

This means the emulator's offline mode is not being detected.

## Root Cause
`steam_settings/offline.txt` file contained instructional text instead of
being empty. The Goldberg Steam emulator checks for file existence — having
wrong content doesn't break detection *per se*, but some repacks ship this
file incorrectly formatted.

## Verification Structure
```
E:\Persona.5.Royal\
├── P5R.exe                   # Main game executable (~379 MB)
├── steam_api64.dll           # Steam API hook (emulator)
├── steamclient64.dll         # Steam client emulator
├── install.vdf               # Install manifest
├── steam_settings/           # Emulator config directory
│   ├── offline.txt           # ← MUST be empty
│   ├── steam_appid.txt       # 1687950 (P5R's Steam App ID)
│   ├── force_language.txt    # tchinese
│   ├── force_account_name.txt # WTLS
│   └── force_steamid.txt     # 76561198293599061
├── CPK/                      # Game data archives
├── bin/                      # Tools (crash handler, save remover)
└── userdata/333333333/1687950/  # Emulated save directory
```

## Fix
```bash
echo -n "" > "/mnt/e/Persona.5.Royal/steam_settings/offline.txt"
```

## Launch
From Windows Explorer:
```
E:\Persona.5.Royal\P5R.exe
```
