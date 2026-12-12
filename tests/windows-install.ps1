# Run in a separate Windows PowerShell process after building lesscode-core.
param([string]$Core = 'native/target/debug/lesscode-core.exe')
$ErrorActionPreference = 'Stop'
$root = Join-Path ([IO.Path]::GetTempPath()) ("lesscode test " + [Guid]::NewGuid().ToString('N'))
$env:USERPROFILE = Join-Path $root 'profile'
$env:LESSCODE_INSTALL_DIR = Join-Path $root 'bin'
$env:LESSCODE_WITH_MODEL = '0'
$env:LESSCODE_WITH_KIRO = '0'
$env:LESSCODE_ADD_TO_PATH = '0'
$env:CI = 'true'
$env:PATH = $PSHOME
function py { throw 'Unexpected Python launcher' }
function python { throw 'Unexpected Python call' }
function python3 { throw 'Unexpected Python call' }
function Invoke-WebRequest($Uri, $OutFile, [switch]$UseBasicParsing) {
    Copy-Item -LiteralPath (Join-Path $root (Split-Path -Leaf $Uri)) -Destination $OutFile
}

try {
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $stage = Join-Path $root 'lesscode-core-x86_64-pc-windows-msvc'
    [IO.Directory]::CreateDirectory((Join-Path $stage 'scripts')) | Out-Null
    Copy-Item -LiteralPath $Core -Destination (Join-Path $stage 'lesscode-core.exe')
    Copy-Item -LiteralPath 'scripts/lesscode-setup.ps1' -Destination (Join-Path $stage 'scripts')
    Copy-Item -LiteralPath '.agents' -Destination $stage -Recurse -Force
    Copy-Item -Path 'LICENSE','native/LICENSES.md','native/THIRD_PARTY_NOTICES.txt' -Destination $stage
    $zip = "$stage.zip"
    [IO.Compression.ZipFile]::CreateFromDirectory($stage, $zip, 'Optimal', $true)
    Set-Content -LiteralPath "$zip.sha256" -Encoding ASCII -Value (Get-FileHash -LiteralPath $zip).Hash
    $profiles = '.agents','.claude','.zcode','.gemini/config'
    foreach ($dir in $profiles) {
        [IO.Directory]::CreateDirectory((Join-Path $env:USERPROFILE $dir)) | Out-Null
    }
    $env:LESSCODE_WITH_SKILLS = '0'
    & ./scripts/install.ps1
    if (Test-Path -LiteralPath (Join-Path $env:USERPROFILE '.agents/skills')) { throw 'Opt-out ignored' }
    $env:LESSCODE_WITH_SKILLS = '1'
    & ./scripts/install.ps1
    & ./scripts/install.ps1
    foreach ($dir in $profiles) {
        $skills = Join-Path $env:USERPROFILE "$dir/skills"
        if (@(Get-ChildItem -LiteralPath $skills -Filter SKILL.md -File -Recurse).Count -ne 5) {
            throw "Incomplete skills under $skills"
        }
        if (-not (Test-Path -LiteralPath (Join-Path $skills 'protect-before-reduce/templates/tasks.md'))) {
            throw 'Missing template'
        }
    }
    & (Join-Path $env:LESSCODE_INSTALL_DIR 'lesscode-setup.ps1') -Status
    $custom = Join-Path $env:USERPROFILE '.claude/skills/deconvolute/SKILL.md'
    Set-Content -LiteralPath $custom -Value 'custom'
    try {
        & ./scripts/install.ps1
        throw 'Expected a conflict'
    } catch {
        if ($_.Exception.Message -notlike '*No skills were written*') { throw }
    }
    if ((Get-Content -LiteralPath $custom) -ne 'custom') { throw 'Local edits lost' }
    $env:LESSCODE_WITH_KIRO = 'only'
    $asset = Join-Path $root 'kiro-cli-v1.1.0-x86_64-pc-windows-msvc.zip'
    Set-Content -LiteralPath $asset -Value 'invalid download'
    try {
        & ./scripts/install.ps1
        throw 'Expected Kiro checksum failure'
    } catch {
        if ($_.Exception.Message -notlike '*Checksum mismatch for kiro-cli*') { throw }
    }
    if (Test-Path -LiteralPath (Join-Path $env:LESSCODE_INSTALL_DIR 'kiro-cli.exe')) {
        throw 'An unverified Kiro binary was installed'
    }
    Write-Host 'Windows installation without Python passed.'
} finally {
    if (Test-Path -LiteralPath $root) { Remove-Item -LiteralPath $root -Recurse -Force }
}
