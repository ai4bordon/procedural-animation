@echo off
setlocal
if defined MOTION_VC_SETUP call "%MOTION_VC_SETUP%" >nul
if errorlevel 1 exit /b 1
cl /nologo /std:c++17 /O2 /EHsc /LD /openmp /utf-8 /fp:fast model.cpp /link /out:scene.dll
exit /b %errorlevel%
