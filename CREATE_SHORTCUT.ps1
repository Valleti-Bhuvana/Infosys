$WshShell = New-Object -ComObject WScript.Shell
$DesktopPath = [System.IO.Path]::Combine($env:USERPROFILE, "Desktop")
$Shortcut = $WshShell.CreateShortcut([System.IO.Path]::Combine($DesktopPath, "StockAI.lnk"))
$CurrentPath = (Get-Location).Path
$Shortcut.TargetPath = [System.IO.Path]::Combine($CurrentPath, "RUN_APP.bat")
$Shortcut.WorkingDirectory = $CurrentPath
$Shortcut.IconLocation = "shell32.dll, 80" # Generic "Up" Arrow Icon
$Shortcut.Description = "Launch StockAI Prediction Dashboard"
$Shortcut.Save()

echo "-----------------------------------------------"
echo " SUCCESS: StockAI Shortcut created on Desktop! "
echo "-----------------------------------------------"
pause
