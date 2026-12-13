@echo off
setlocal
set "KEY=C:\QNXWorkspace\moirai_vm_key"
set "SDK=C:\qnx800"
if not exist "%KEY%" (echo Dedicated SSH key missing. & exit /b 1)
if not exist "%SDK%\qnxsdp-env.bat" (echo QNX SDK missing. & exit /b 1)
call "%SDK%\qnxsdp-env.bat" || exit /b 1
cd /d "%~dp0.." || exit /b 1
if not exist build\qnx mkdir build\qnx
q++ -Vgcc_ntox86_64 -std=c++17 -D_QNX_SOURCE -O2 -Wall -Wextra -Wpedantic src/main.cpp src/planner.cpp src/verifier.cpp src/runtime.cpp src/benchmark.cpp src/robust.cpp -o build/qnx/moirai || goto fail
set "OPTS=-o BatchMode=yes -o IdentitiesOnly=yes -o StrictHostKeyChecking=yes -o MACs=hmac-sha2-256 -o ConnectTimeout=5 -i %KEY%"
set "TARGET=qnxuser@127.0.0.1"
ssh -p 2222 %OPTS% %TARGET% "uname -a && mkdir -p /tmp/moirai" || goto fail
scp -P 2222 %OPTS% build/qnx/moirai %TARGET%:/tmp/moirai/moirai.new || goto fail
scp -P 2222 %OPTS% scenarios/balanced.txt %TARGET%:/tmp/moirai/balanced.smoke.txt || goto fail
ssh -p 2222 %OPTS% %TARGET% "cd /tmp/moirai && chmod +x moirai.new && ./moirai.new plan balanced.smoke.txt balanced.smoke.policy && ./moirai.new verify balanced.smoke.txt balanced.smoke.policy && ./moirai.new atlas balanced.smoke.txt && ./moirai.new run balanced.smoke.txt balanced.smoke.policy 100" || goto fail
ssh -p 2222 %OPTS% %TARGET% "cd /tmp/moirai && if test -f moirai; then cp moirai moirai.previous || exit 1; fi; mv moirai.new moirai" || goto fail
echo Deployment complete. Previous target executable retained as moirai.previous when present.
exit /b 0
:fail
echo Build, transfer, or validation failed. Read the error above. Do not assume deployment succeeded.
exit /b 1
