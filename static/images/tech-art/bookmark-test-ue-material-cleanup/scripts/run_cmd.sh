#!/bin/bash
# run_cmd.sh <script.py> : runs one step in a UE 5.2 commandlet and prints its log lines
export MSYS_NO_PATHCONV=1; n=$(basename $1 .py); s=$(date +%s)
timeout ${2:-300} env "UE-LocalDataCachePath=C:/gfxtest/MaterialCleanup/DDC5.2" "/c/Program Files/Epic Games/UE_5.2/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" C:/gfxtest/MaterialCleanup/MaterialCleanup.uproject -run=pythonscript "-script=C:/gfxtest/MaterialCleanup/Scripts/$1" -AllowCommandletRendering -unattended -nop4 -nosplash "-abslog=C:/gfxtest/MaterialCleanup/Logs/$n.log" >/dev/null 2>&1
echo "$1 exit=$? wall=$(( $(date +%s)-s ))s"; grep -E "LogPython|Failed to compile Material|MaterialEditorStats: Error|Fatal|\[SM[56]\]|Assertion" /c/gfxtest/MaterialCleanup/Logs/$n.log | cut -c1-300 | tail -40
