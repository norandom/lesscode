# Install the lesscode-core binary from a GitHub release (Windows x64),
# and offer optional model setup in an interactive terminal.
#
#   irm https://github.com/norandom/lesscode/releases/latest/download/install.ps1 | iex
#
# Environment:
#   LESSCODE_VERSION      release to install, for example 1.0.1 (default: latest)
#   LESSCODE_INSTALL_DIR  directory for the binaries
#                         (default: %LOCALAPPDATA%\Programs\lesscode-core\bin)
#   LESSCODE_ADD_TO_PATH  set to 1 to append the directory to the user PATH
#   LESSCODE_WITH_SKILLS  set to 0 to skip per-user agent skills
#   LESSCODE_WITH_MODEL   1 installs the helper without prompts, 0 skips it
#                         (default: offer setup in an interactive terminal)
#
# For each binary the script downloads one archive and its SHA-256 file, verifies
# the digest, and copies the binary and its license notices. It needs no
# administrator rights and leaves PATH unchanged unless LESSCODE_ADD_TO_PATH is 1.
# Works in Windows PowerShell 5.1 and PowerShell 7.

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

$repo = 'norandom/lesscode'
$version = if ($env:LESSCODE_VERSION) { $env:LESSCODE_VERSION } else { 'latest' }
$installDir = if ($env:LESSCODE_INSTALL_DIR) { $env:LESSCODE_INSTALL_DIR } else {
    Join-Path $env:LOCALAPPDATA 'Programs\lesscode-core\bin'
}

if (-not [Environment]::Is64BitOperatingSystem) {
    throw 'install.ps1: only 64-bit Windows is supported; build from source instead.'
}

$base = if ($version -eq 'latest') {
    "https://github.com/$repo/releases/latest/download"
} else {
    "https://github.com/$repo/releases/download/v$($version.TrimStart('v'))"
}

[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12

$python = Get-Command py -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
$pythonArgs = @('-3', '-I')
if (-not $python) {
    $python = Get-Command python -CommandType Application -ErrorAction SilentlyContinue |
        Where-Object { $_.Source -notmatch 'WindowsApps' } | Select-Object -First 1
    $pythonArgs = @('-I')
}
$setup = Join-Path $installDir 'lesscode-setup.py'
$hasSetup = $false

# One binary: its archive, the digest check, the copy. The notices of
# lesscode-core lie beside it; those of another binary in a folder of its own.
function Install-Binary([string]$binary, [string]$noticeDir) {
    $name = "$binary-x86_64-pc-windows-msvc"
    $archive = "$name.zip"
    $work = Join-Path ([IO.Path]::GetTempPath()) ("lesscode-install-" + [Guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $work | Out-Null
    try {
        Write-Host "Downloading $archive ($version)"
        $zip = Join-Path $work $archive
        Invoke-WebRequest -UseBasicParsing -Uri "$base/$archive" -OutFile $zip
        Invoke-WebRequest -UseBasicParsing -Uri "$base/$archive.sha256" -OutFile "$zip.sha256"

        $expected = ((Get-Content "$zip.sha256" -TotalCount 1) -split '\s+')[0].ToLowerInvariant()
        $actual = (Get-FileHash -Algorithm SHA256 -Path $zip).Hash.ToLowerInvariant()
        if (-not $expected -or $expected -ne $actual) {
            throw "install.ps1: checksum mismatch for $archive (expected $expected, got $actual)."
        }

        Expand-Archive -Path $zip -DestinationPath $work
        New-Item -ItemType Directory -Force -Path $installDir, $noticeDir | Out-Null
        Copy-Item -Force -Path (Join-Path $work "$name\$binary.exe") -Destination $installDir
        foreach ($file in 'LICENSE', 'LICENSES.md', 'THIRD_PARTY_NOTICES.txt') {
            Copy-Item -Force -Path (Join-Path $work "$name\$file") -Destination $noticeDir
        }
        $bundled = Join-Path $work "$name/scripts/lesscode-setup.py"
        if ($binary -eq 'lesscode-core' -and (Test-Path -LiteralPath $bundled)) {
            Copy-Item -Force -LiteralPath $bundled -Destination $setup
            $script:hasSetup = $true
        }
        if ($binary -eq 'lesscode-core' -and $env:LESSCODE_WITH_SKILLS -ne '0') {
            $skills = Join-Path $work "$name/scripts/install-skills.py"
            if (-not (Test-Path -LiteralPath $skills)) {
                Write-Host 'This archive predates bundled skills. See https://github.com/norandom/lesscode/blob/main/docs/agents.md'
            } elseif ($python) {
                & $python.Source @pythonArgs $skills --global
                if ($LASTEXITCODE -ne 0) { throw 'install.ps1: skill installation failed.' }
            } else {
                Write-Warning 'Skipped skills. Install Python 3.9+ and rerun the installer.'
            }
        }
    } finally {
        Remove-Item -Recurse -Force -Path $work -ErrorAction SilentlyContinue
    }

    $exe = Join-Path $installDir "$binary.exe"
    $installed = & $exe --version
    if ($LASTEXITCODE -ne 0) {
        throw 'install.ps1: the installed binary does not run on this system.'
    }
    Write-Host "Installed $installed to $exe"
}

Install-Binary 'lesscode-core' $installDir
$interactiveSetup = $hasSetup -and $python -and -not $env:LESSCODE_WITH_MODEL -and
    -not $env:CI -and -not [Console]::IsInputRedirected -and -not [Console]::IsOutputRedirected
if ($env:LESSCODE_WITH_MODEL -eq '1' -or $interactiveSetup) {
    Install-Binary 'lesscode-model' (Join-Path $installDir 'lesscode-model-notices')
}

if ($hasSetup -and $python) {
    if ($interactiveSetup) {
        & $python.Source @pythonArgs $setup --install
        if ($LASTEXITCODE -ne 0) { Write-Warning 'Model setup incomplete. Run lesscode-setup.py again.' }
    } else {
        & $python.Source @pythonArgs $setup --install --status
    }
} else {
    Write-Warning 'Model setup unavailable. Missing lesscode-model or endpoint settings block regenerate run. Discovery and checked steps still work. See https://github.com/norandom/lesscode/blob/main/docs/model-endpoint.md'
}

$userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
$onPath = @($userPath -split ';') -contains $installDir
if (-not $onPath -and $env:LESSCODE_ADD_TO_PATH -eq '1') {
    $newPath = (@($userPath -split ';' | Where-Object { $_ }) + $installDir) -join ';'
    [Environment]::SetEnvironmentVariable('Path', $newPath, 'User')
    Write-Host "Added $installDir to the user PATH. Open a new terminal to use it."
} elseif (-not $onPath) {
    Write-Host "Add $installDir to PATH to run lesscode-core by name; the Git hook needs that."
}
