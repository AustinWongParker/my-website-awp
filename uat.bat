@echo off
rem Starts the UAT (testing) copy, from either folder.
if not defined PORT set PORT=5001
call "%~dp0..\my-website-awp-uat\start.bat"
