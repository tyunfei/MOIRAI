@echo off
setlocal
set "QEMU=C:\Program Files\qemu\qemu-system-x86_64.exe"
set "IMAGE=C:\qnx800\images\qemu\qemu\output"
if not exist "%QEMU%" (echo QEMU executable missing. & exit /b 1)
if not exist "%IMAGE%\disk-qemu.vmdk" (echo QNX disk missing. & exit /b 1)
cd /d "%IMAGE%" || exit /b 1
echo Starting QNX. Do not launch a second VM on the same disk.
"%QEMU%" -accel tcg -cpu max -smp 2 -m 4096 -drive file=disk-qemu.vmdk,if=ide,format=vmdk -netdev user,id=net0,hostfwd=tcp:127.0.0.1:2222-:22 -device virtio-net-pci,netdev=net0 -display none -serial stdio -monitor none
exit /b %errorlevel%
