@echo off
setlocal
pushd "%~dp0"
python -m src.assembler %*
set "result=%errorlevel%"
popd
exit /b %result%
