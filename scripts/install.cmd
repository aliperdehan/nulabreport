@echo off
rem ============================================================================
rem  nulabreport - installer for Windows (plain cmd; the twin of install.sh)
rem
rem  Makes this folder visible to LaTeX and to pandoc, without copying anything
rem  into your TeX Live installation:
rem
rem     %TEXMFHOME%\tex\latex\nulabreport          -> this folder's package\ (only the package is on TeX's search path)
rem     <pandoc data dir>\csl\{nu-labreport,ieee}.csl -> the CSLs in package\metadata
rem
rem  Each one is, in this order of preference:
rem    1. a symbolic link (needs Windows "Developer Mode" or an administrator),
rem    2. a junction (folders only; needs nothing special, stays live),
rem    3. a COPY, with a marker file next to it. A copy goes stale: run this
rem       script again after every update.
rem
rem  Safe to run again. Usage:   scripts\install.cmd
rem                              scripts\install.cmd --uninstall
rem  Everything is plain cmd. PowerShell is not used.
rem ============================================================================
setlocal EnableExtensions DisableDelayedExpansion

for %%I in ("%~dp0..") do set "HERE=%%~fI"
set "FAILED=0"
set "UNINSTALL=0"
if /i "%~1"=="--uninstall" set "UNINSTALL=1"

rem --- where LaTeX looks for personal packages --------------------------------
set "TEXMFHOME="
for /f "usebackq delims=" %%A in (`kpsewhich -var-value=TEXMFHOME 2^>nul`) do set "TEXMFHOME=%%A"
if defined TEXMFHOME goto have_texmfhome
set "TEXMFHOME=%USERPROFILE%\texmf"
set "NO_KPSE=1"
:have_texmfhome
set "TEXMFHOME=%TEXMFHOME:/=\%"
set "TEXDIR=%TEXMFHOME%\tex\latex"
set "TEXLINK=%TEXDIR%\nulabreport"

rem --- where pandoc looks for citation styles ---------------------------------
set "PANDOC_DATA="
for /f "usebackq tokens=1,* delims=:" %%A in (`pandoc --version 2^>nul ^| findstr /b /c:"User data directory:"`) do set "PANDOC_DATA=%%B"
if not defined PANDOC_DATA goto pandoc_fallback
if "%PANDOC_DATA:~0,1%"==" " set "PANDOC_DATA=%PANDOC_DATA:~1%"
goto have_pandoc
:pandoc_fallback
set "PANDOC_DATA=%APPDATA%\pandoc"
:have_pandoc
set "CSLDIR=%PANDOC_DATA%\csl"

if "%UNINSTALL%"=="1" goto uninstall

echo.
echo Installing nulabreport from:
echo   %HERE%
echo.
set "GITSYM="
for /f "delims=" %%A in ('git -C "%HERE%" config core.symlinks 2^>nul') do set "GITSYM=%%A"
if /i "%GITSYM%"=="false" call :symlinks_off
if defined NO_KPSE echo   note kpsewhich is not on PATH, so TEXMFHOME is assumed to be %TEXMFHOME%
if defined NO_KPSE echo        Put TeX Live's bin folder on PATH and run this again if LaTeX does not find the package.

rem --- 1. LaTeX ---------------------------------------------------------------
echo LaTeX package
if not exist "%TEXDIR%\" mkdir "%TEXDIR%"
call :place dir "%HERE%\package" "%TEXLINK%"
if errorlevel 1 set "FAILED=1"

rem --- 2. pandoc citation style -----------------------------------------------
echo Citation styles
if not exist "%CSLDIR%\" mkdir "%CSLDIR%"
for %%C in (nu-labreport.csl ieee.csl) do (
  call :place file "%HERE%\package\metadata\%%C" "%CSLDIR%\%%C"
  if errorlevel 1 set "FAILED=1"
)

rem --- 3. verify (from a neutral folder, so the current folder cannot help) ---
echo.
echo Checking
pushd "%TEMP%"
set "FOUND="
for /f "usebackq delims=" %%A in (`kpsewhich nulabreport.sty 2^>nul`) do set "FOUND=%%A"
if defined FOUND echo   ok   LaTeX finds nulabreport.sty  ^(%FOUND%^)
if not defined FOUND echo   fail LaTeX cannot find nulabreport.sty
if not defined FOUND echo        TEXMFHOME is: %TEXMFHOME%
if not defined FOUND echo        Check it with:  kpsewhich -var-value=TEXMFHOME
if not defined FOUND set "FAILED=1"

set "FOUND="
for /f "usebackq delims=" %%A in (`kpsewhich nu-logo.png 2^>nul`) do set "FOUND=%%A"
if defined FOUND echo   ok   LaTeX finds nu-logo.png
if not defined FOUND echo        nu-logo.png not found by kpsewhich; a course folder's assets copy will still work

set "FOUND="
for /f "usebackq delims=" %%A in (`kpsewhich chemicals.tex 2^>nul`) do set "FOUND=%%A"
if defined FOUND echo   ok   LaTeX finds chemicals.tex ^(the compound library^)
if not defined FOUND echo        chemicals.tex not found by kpsewhich
popd

for %%C in (nu-labreport.csl ieee.csl) do (
  if exist "%CSLDIR%\%%C" (
    echo   ok   pandoc finds %%C
  ) else (
    echo   fail pandoc will not find %%C
    set "FAILED=1"
  )
)

for %%T in (pandoc lualatex) do call :have_tool %%T

echo.
echo To start a new report folder ^(see the manual, "A new report folder"^):
echo   copy "%HERE%\templates\preamble.tex" "<report folder>\"      a real file; set the course option in it
echo   mklink "<report folder>\metadata.yaml"   "%HERE%\package\metadata\metadata.yaml"
echo   mklink "<report folder>\nulab.bib"       "%HERE%\package\library\nulab.bib"
echo   mklink "<report folder>\nulabreport.lua" "%HERE%\package\metadata\nulabreport.lua"
echo   course option: orgchem ^| genchem ^| qca ^| biochem   ^(genchem: link genchem-metadata.yaml^)
echo.
echo These three must be LINKS, never copies: a copy goes stale without a word.
echo mklink on a file needs Windows Developer Mode ^(Settings, System, For developers;
echo on newer builds Settings, System, Advanced, For developers^) or an administrator
echo command prompt. Enable it once. If you cannot, copy the file and run the copy
echo again after every update of this folder: you are then responsible for keeping it fresh.
echo.
echo Or start from a template:  %HERE%\templates\
echo Later, to update without disturbing your own chemicals.tex / nulab.bib:
echo   python "%HERE%\scripts\update.py" status
echo.
echo The manual is docs\nulabreport-manual.pdf in this folder.
echo.
if "%FAILED%"=="1" exit /b 1
exit /b 0


rem ============================================================================
:uninstall
echo Removing links and copies made by this script ^(the files in %HERE% are left alone^)
set "P_KIND=dir"
set "P_DST=%TEXLINK%"
call :clear
set "P_KIND=file"
for %%C in (nu-labreport.csl ieee.csl) do call :uninstall_csl "%%C"
exit /b 0


rem ============================================================================
rem  :uninstall_csl NAME  remove a CSL link or marked copy
:uninstall_csl
set "P_DST=%CSLDIR%\%~1"
call :clear
exit /b 0

rem  :have_tool NAME      ok / fail line for a program on PATH
:have_tool
where %1 >nul 2>&1
if errorlevel 1 goto have_tool_no
echo   ok   %1 is installed
exit /b 0
:have_tool_no
echo   fail %1 is NOT installed ^(or not on PATH^)
set "FAILED=1"
exit /b 0


rem ============================================================================
rem  :place KIND SOURCE TARGET      KIND is "dir" or "file"
rem  Replaces what an earlier run made, never anything else.
:place
set "P_KIND=%~1"
set "P_SRC=%~2"
set "P_DST=%~3"
call :clear
if errorlevel 1 exit /b 1
if "%P_KIND%"=="dir" goto place_dir
mklink "%P_DST%" "%P_SRC%" >nul 2>&1
if not errorlevel 1 goto linked_sym
echo   note a symbolic link for a file needs Windows Developer Mode or an administrator prompt
goto copy_file

:place_dir
mklink /D "%P_DST%" "%P_SRC%" >nul 2>&1
if not errorlevel 1 goto linked_sym
mklink /J "%P_DST%" "%P_SRC%" >nul 2>&1
if not errorlevel 1 goto linked_junc
goto copy_dir

:linked_sym
echo   ok   linked %P_DST%  ^(symbolic link^)
exit /b 0
:linked_junc
echo   ok   linked %P_DST%  ^(junction: live, an edit or a git pull shows at once^)
exit /b 0

:copy_file
copy /Y "%P_SRC%" "%P_DST%" >nul
if errorlevel 1 goto copy_failed
goto copy_note
:copy_dir
robocopy "%P_SRC%" "%P_DST%" /MIR /XD .git _superseded backups pubchem nulab-backups /NFL /NDL /NJH /NJS /NP >nul
if %errorlevel% GEQ 8 goto copy_failed
:copy_note
> "%P_DST%.nulabreport-copy" echo copy of %P_SRC%
echo   WARN %P_DST%
echo        is a COPY, not a link. A copy does not follow updates: run
echo        scripts\install.cmd again after every update of %HERE%
exit /b 0
:copy_failed
echo   fail could not create %P_DST%
exit /b 1


rem ============================================================================
rem  :clear      remove what an earlier run made at P_DST (kind in P_KIND)
rem  Returns 1 only when something else is in the way.
:clear
set "C_DIR="
set "C_NAME="
for %%I in ("%P_DST%") do set "C_DIR=%%~dpI"
for %%I in ("%P_DST%") do set "C_NAME=%%~nxI"
dir /AL /B "%C_DIR%" 2>nul | findstr /x /i /l /c:"%C_NAME%" >nul
if not errorlevel 1 goto clear_link
if exist "%P_DST%.nulabreport-copy" goto clear_copy
if exist "%P_DST%" goto clear_foreign
exit /b 0

:clear_link
if "%P_KIND%"=="dir" rmdir "%P_DST%"
if not "%P_KIND%"=="dir" del /f /q "%P_DST%"
if exist "%P_DST%.nulabreport-copy" del /f /q "%P_DST%.nulabreport-copy"
echo   ok   removed the old link %P_DST%
exit /b 0

:clear_copy
if "%P_KIND%"=="dir" rmdir /s /q "%P_DST%"
if not "%P_KIND%"=="dir" del /f /q "%P_DST%"
del /f /q "%P_DST%.nulabreport-copy"
echo   ok   removed the old copy %P_DST%
exit /b 0

:clear_foreign
echo   fail %P_DST% exists and was not made by this script: move it aside first
exit /b 1

:symlinks_off
echo   note git here has core.symlinks=false: this checkout holds the repository's symbolic links as plain text files,
echo        so parts-mode reports and the smoke test will fail. Turn on Developer Mode ^(Settings, System, For developers^)
echo        and clone again with:  git clone -c core.symlinks=true ^<url^>
echo.
exit /b 0
