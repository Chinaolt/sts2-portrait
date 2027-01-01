@echo off
cd /d "%~dp0"
"%SystemRoot%\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /platform:anycpu /out:Lite\CardCheck.exe CardCheck.cs
