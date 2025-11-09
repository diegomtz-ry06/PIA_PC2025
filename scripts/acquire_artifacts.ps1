# -----------------------------------------------------------------------------
# Tarea 1: Adquisición Simulada de Artefactos
# Este script de PowerShell es llamado por Python para:
# 1. Copiar archivos específicos (.log, .jpg, .pdf, .docx) de una fuente.
# 2. Calcular el hash SHA256 de los archivos copiados (en el destino).
# 3. Exportar un 'manifest.csv' con los nombres y hashes.
# -----------------------------------------------------------------------------

param (
    [Parameter(Mandatory=$true)]
    [string]$SourcePath,

    [Parameter(Mandatory=$true)]
    [string]$DestinationPath,

    [Parameter(Mandatory=$true)]
    [string]$ManifestPath
)

try {
    Write-Host "Iniciando adquisición..."
    Write-Host "Fuente: $SourcePath"
    Write-Host "Destino: $DestinationPath"

    # 1. Asegurar que el directorio de destino exista
    if (-not (Test-Path $DestinationPath)) {
        New-Item -ItemType Directory -Path $DestinationPath -Force | Out-Null
    }

    # 2. Definir los filtros de archivos a "adquirir"
    $includeFilters = @("*.log", "*.jpg", "*.pdf", "*.docx")
    
    # 3. Obtener los archivos, copiarlos y calcular sus hashes
    $manifestData = Get-ChildItem -Path $SourcePath -Recurse -File -Include $includeFilters | ForEach-Object {
        $sourceFile = $_
        $destFile = Join-Path $DestinationPath $sourceFile.Name

        # Copiar el archivo al directorio de evidencia
        Copy-Item -Path $sourceFile.FullName -Destination $destFile -Force
        
        # Calcular el hash del archivo *copiado* para el manifiesto [cite: 4984-5015]
        $hashInfo = Get-FileHash -Path $destFile -Algorithm SHA256
        
        Write-Host "Adquirido: $($sourceFile.Name) | Hash: $($hashInfo.Hash)"

        # Crear un objeto para el CSV
        [PSCustomObject]@{
            FileName   = $sourceFile.Name
            SHA256Hash = $hashInfo.Hash
        }
    }

    # 4. Exportar el manifiesto a CSV
    $manifestData | Export-Csv -Path $ManifestPath -NoTypeInformation -Encoding UTF8
    
    Write-Host "Adquisición completada. Manifiesto guardado en: $ManifestPath"
    exit 0
}
catch {
    Write-Error "Error durante la adquisición: $($_.Exception.Message)"
    exit 1
}