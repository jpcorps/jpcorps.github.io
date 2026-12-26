#!/bin/bash
# usage: run_editor.sh <script name without .py>
exec timeout 200 env 'UE-LocalDataCachePath=C:/gfxtest/DDC' "/c/Program Files/Epic Games/UE_5.2/Engine/Binaries/Win64/UnrealEditor.exe" \
 C:/gfxtest/OcclusionCutout/OcclusionCutout.uproject "-ExecCmds=py C:/gfxtest/OcclusionCutout/Scripts/${1}.py" -nosplash -unattended -nop4 "-abslog=C:/gfxtest/OcclusionCutout/${1}.log"
