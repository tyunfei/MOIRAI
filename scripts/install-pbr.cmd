@echo off
setlocal
cd /d "%~dp0.."
powershell -NoProfile -Command "$ErrorActionPreference='Stop'; $p=Join-Path (Get-Location) 'web\app.js'; $url='https://raw.githubusercontent.com/mrdoob/three.js/r160/build/three.min.js'; $js=[IO.File]::ReadAllText($p); if($js.Contains('MOIRAI_VENDOR_R160_BEGIN')){Write-Host 'Three.js already installed.'; exit 0}; $r=Invoke-WebRequest -UseBasicParsing -Uri $url; $lib=$r.Content; if($lib.Length -lt 400000 -or $lib -notmatch 'SPDX-License-Identifier: MIT' -or $lib -notmatch 'three.js'){throw 'Unexpected Three.js download; app.js left unchanged'}; $tmp=$p+'.pbr.tmp'; [IO.File]::WriteAllText($tmp,('// MOIRAI_VENDOR_R160_BEGIN'+[Environment]::NewLine+$lib+[Environment]::NewLine+'// MOIRAI_VENDOR_R160_END'+[Environment]::NewLine+$js),[Text.UTF8Encoding]::new($false)); Copy-Item $p ($p+'.pre-pbr.bak') -Force; Move-Item $tmp $p -Force; Write-Host 'Three.js r160 installed locally. Restart dashboard and hard refresh.'"
if errorlevel 1 (echo Installation failed. Existing app remains available. & pause & exit /b 1)
pause
