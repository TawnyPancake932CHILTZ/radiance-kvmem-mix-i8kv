rem EDIT: LAB, SRC, RAD_ROCM_ROOT, RAD_VCVARS, RAD_BUILD, RAD_TMP, PATH, and RAD_KVMEM_SOURCE_DIR for your machine.
@echo off
setlocal EnableExtensions
set "LAB=H:\radiance-kvmem"
set "SRC=%LAB%\experiments\radiance-2.2-base\radiance-689f554596d668c24efcf60f0ea74e47c7b01338"
set "RAD_ROCM_ROOT=H:\LocalAI\sdk\rocm-10.1.0-gfx110x"
set "RAD_VCVARS=C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat"
set "RAD_GPU_TARGETS=gfx1101"
set "RAD_BUILD=%LAB%\experiments\build-radiance-2.9-kvmem"
set "RAD_JOBS=12"
set "RAD_TMP=%LAB%\experiments\tmp-kvmem"
set "PATH=H:\LocalAI\tools\cmake-4.5.2-windows-x86_64\bin;H:\LocalAI\tools\ninja-1.13.2;%PATH%"
if not defined RAD_TARGETS set "RAD_TARGETS=radiance-kvmem-server"
if not defined RAD_NINJA_ARGS set "RAD_NINJA_ARGS=-k 0"
call "%SRC%\win\build.cmd" "-DPython3_EXECUTABLE=%LAB%\venv\Scripts\python.exe" "-DRAD_KVMEM_SOURCE_DIR=H:/radiance-kvmem/src/kvmem"
exit /b %errorlevel%
