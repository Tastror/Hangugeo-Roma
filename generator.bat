@echo off
setlocal
pushd "%~dp0" || exit /b 1
where pyinstaller >nul 2>&1 || call conda activate
pyinstaller -F -w hangugeo-UI.py -n hangugeo-roma --manifest hangugeo.manifest --add-data "fonts;fonts" --add-data "hangugeo.json;." && copy /Y hangugeo.json dist\hangugeo.json >nul
set "build_result=%errorlevel%"
popd
exit /b %build_result%
