param([ValidateSet('Remotion','HyperFrames','Blender','Ambos','Todos')][string]$Engine = 'Ambos')
$ErrorActionPreference = 'Stop'
$folders = if ($Engine -in @('Ambos','Todos')) { @('remotion','hyperframes') } elseif ($Engine -eq 'Blender') { @() } else { @($Engine.ToLowerInvariant()) }
if ($Engine -in @('Blender','Todos')) {
    & python (Join-Path $PSScriptRoot 'scripts/blender_motion.py') doctor
    if ($LASTEXITCODE -ne 0) { throw 'Blender nao encontrado. Instale pelo site oficial ou configure BLENDER_EXECUTABLE.' }
}
foreach ($folder in $folders) {
    Push-Location (Join-Path $PSScriptRoot "motion/$folder")
    try {
        & npm.cmd ci
        if ($LASTEXITCODE -ne 0) { throw "Falha ao instalar $folder." }
        & npm.cmd run lint
        if ($LASTEXITCODE -ne 0) { throw "Verificacao falhou: $folder." }
        if ($folder -eq 'remotion') {
            & node build-player.cjs
            if ($LASTEXITCODE -ne 0) { throw 'Falha ao reconstruir Player Remotion.' }
        }
    } finally { Pop-Location }
}
Write-Host 'Motores de criacao preparados. Montagem final: Concat.'
