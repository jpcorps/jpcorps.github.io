#!/bin/bash
# run_ed.sh <script.py> <logname> : full editor with a window
export MSYS_NO_PATHCONV=1
timeout ${3:-170} env "UE-LocalDataCachePath=C:/gfxtest/MaterialCleanup/DDC5.2" "/c/Program Files/Epic Games/UE_5.2/Engine/Binaries/Win64/UnrealEditor.exe" C:/gfxtest/MaterialCleanup/MaterialCleanup.uproject "-ExecCmds=py C:/gfxtest/MaterialCleanup/Scripts/$1" -nosplash -unattended -nop4 "-abslog=C:/gfxtest/MaterialCleanup/Logs/$2.log" >/dev/null 2>&1; echo "$2 exit $?"
