@echo off
title PDF Stüdyosu Masaüstü Uygulaması
if exist "%~dp0dist\PDF_Studyo\PDF_Studyo.exe" (
    start "" "%~dp0dist\PDF_Studyo\PDF_Studyo.exe" %*
) else (
    start "" pythonw "%~dp0pdf_app.py" %*
)
exit
