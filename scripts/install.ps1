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
#   LESSCODE_WITH_KIRO    1 adds OpenIDEA kiro-cli, only installs just it, 0 skips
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

$setup = Join-Path $installDir 'lesscode-setup.ps1'
$hasSetup = $false

function Install-LesscodeSkills([string]$Source) {
    $roots = @('.agents')
    foreach ($profileDir in '.claude', '.zcode', '.gemini/config') {
        if (Test-Path -LiteralPath (Join-Path $env:USERPROFILE $profileDir) -PathType Container) {
            $roots += $profileDir
        }
    }
    $pending = @{}
    foreach ($root in $roots) {
        $target = Join-Path $env:USERPROFILE "$root/skills"
        for ($parent = $target; $parent -and $parent -ne $env:USERPROFILE; $parent = Split-Path -Parent $parent) {
            if ((Test-Path -LiteralPath $parent) -and ((Get-Item -LiteralPath $parent -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)) {
                throw "Refusing redirected destination $parent"
            }
        }
        foreach ($name in 'lesscode-discovery','deconvolute','protect-before-reduce','refactor-in-steps','untangle-state') {
            $from = Join-Path $Source $name
            $dest = Join-Path $target $name
            if (-not [IO.File]::Exists((Join-Path $from 'SKILL.md'))) { throw "Missing skill $name" }
            if (-not (Test-Path -LiteralPath $dest)) { $pending[$dest] = $from; continue }
            if ((Get-Item -LiteralPath $dest -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {
                throw "Refusing redirected destination $dest"
            }
            foreach ($doc in Get-ChildItem -LiteralPath $from -File -Recurse -Force) {
                $existing = Join-Path $dest $doc.FullName.Substring($from.Length + 1)
                if (-not [IO.File]::Exists($existing) -or
                    (Get-FileHash -LiteralPath $existing).Hash -ne (Get-FileHash -LiteralPath $doc.FullName).Hash) {
                    throw "Move $dest aside first. No skills were written."
                }
            }
        }
    }
    foreach ($dest in $pending.Keys) {
        [IO.Directory]::CreateDirectory((Split-Path -Parent $dest)) | Out-Null
        Copy-Item -LiteralPath $pending[$dest] -Destination $dest -Recurse -Force
    }
    Write-Host 'Five Lesscode skills installed. Start a fresh session with lesscode-discovery.'
}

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
        $bundled = Join-Path $work "$name/scripts/lesscode-setup.ps1"
        if ($binary -eq 'lesscode-core' -and (Test-Path -LiteralPath $bundled)) {
            Copy-Item -Force -LiteralPath $bundled -Destination $setup
            $script:hasSetup = $true
        }
        if ($binary -eq 'lesscode-core' -and $env:LESSCODE_WITH_SKILLS -ne '0') {
            $skills = Join-Path $work "$name/.agents/skills"
            if (Test-Path -LiteralPath $skills -PathType Container) {
                Install-LesscodeSkills $skills
            } else {
                Write-Host 'This archive predates bundled skills. See https://github.com/norandom/lesscode/blob/main/docs/agents.md'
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

function Install-OpenIdeaKiro {
    $asset = 'kiro-cli-v1.1.0-x86_64-pc-windows-msvc.zip'
    $expected = '7edf626dae1990a00db014279922b6f1d514b94b6c56f7dda7470b713771d2bc'
    $work = Join-Path ([IO.Path]::GetTempPath()) ([IO.Path]::GetRandomFileName())
    New-Item -ItemType Directory -Path $work | Out-Null
    try {
        $zip = Join-Path $work $asset
        $url = "https://github.com/norandom/openidea-kiro/releases/download/v1.1.0/$asset"
        Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $zip
        if ((Get-FileHash -LiteralPath $zip).Hash -ne $expected) {
            throw "Checksum mismatch for $asset"
        }
        Expand-Archive -LiteralPath $zip -DestinationPath $work
        $source = Join-Path $work 'kiro-cli.exe'
        $hash = (Get-FileHash -LiteralPath $source).Hash
        $dest = Join-Path $installDir 'kiro-cli.exe'
        if ((Test-Path -LiteralPath $dest) -or (Get-Command kiro-cli -ErrorAction SilentlyContinue)) {
            if (-not [IO.File]::Exists($dest) -or (Get-FileHash -LiteralPath $dest).Hash -ne $hash) {
                $dest = Join-Path $installDir 'openidea-kiro-cli.exe'
            }
        }
        if ([IO.File]::Exists($dest)) {
            if ((Get-FileHash -LiteralPath $dest).Hash -ne $hash) { throw "Refusing to overwrite $dest" }
        } else {
            [IO.File]::Copy($source, $dest, $false)
        }
        Write-Host "OpenIDEA kiro-cli 1.1.0 installed at $dest. Try & '$dest' code config in your project."
    } finally {
        Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue
    }
}

if ($env:LESSCODE_WITH_KIRO -eq 'only') {
    [IO.Directory]::CreateDirectory($installDir) | Out-Null
    Install-OpenIdeaKiro
    return
}

Install-Binary 'lesscode-core' $installDir
$interactiveSetup = $hasSetup -and -not $env:LESSCODE_WITH_MODEL -and
    -not $env:CI -and -not [Console]::IsInputRedirected -and -not [Console]::IsOutputRedirected
if ($env:LESSCODE_WITH_MODEL -eq '1' -or $interactiveSetup) {
    Install-Binary 'lesscode-model' (Join-Path $installDir 'lesscode-model-notices')
}

if ($hasSetup) {
    Write-Host "To run model setup later, use & '$setup'"
    & $setup -Install -Status:(-not $interactiveSetup)
} else {
    Write-Warning 'Model setup unavailable. Missing lesscode-model or endpoint settings block regenerate run. Discovery and checked steps still work. See https://github.com/norandom/lesscode/blob/main/docs/model-endpoint.md'
}

$installKiro = $env:LESSCODE_WITH_KIRO -eq '1'
if (-not $env:LESSCODE_WITH_KIRO -and -not $env:CI -and
    -not [Console]::IsInputRedirected -and -not [Console]::IsOutputRedirected) {
    $installKiro = (Read-Host 'Install OpenIDEA kiro-cli 1.1.0 for before/after code metrics? [y/N]') -in 'y','yes'
}
if ($installKiro) { Install-OpenIdeaKiro }

$userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
$onPath = @($userPath -split ';') -contains $installDir
if (-not $onPath -and $env:LESSCODE_ADD_TO_PATH -eq '1') {
    $newPath = (@($userPath -split ';' | Where-Object { $_ }) + $installDir) -join ';'
    [Environment]::SetEnvironmentVariable('Path', $newPath, 'User')
    Write-Host "Added $installDir to the user PATH. Open a new terminal to use it."
} elseif (-not $onPath) {
    Write-Host "Add $installDir to PATH to run lesscode-core by name; the Git hook needs that."
}
