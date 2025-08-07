# Invoke-CommandFromFile.ps1
# Este script lee un comando desde un archivo de texto y lo ejecuta.

$payloadFile = ".\payload.txt"

Write-Host "[*] Leyendo el comando desde $payloadFile..."
# Obtenemos el contenido del archivo (que es la cadena "calc.exe")
$commandToRun = Get-Content -Path $payloadFile

Write-Host "[+] Comando a ejecutar: $commandToRun"
Write-Host "[*] Ejecutando el comando..."

# Invoke-Expression toma una cadena de texto y la ejecuta como un comando de PowerShell.
Invoke-Expression -Command $commandToRun