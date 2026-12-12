# Personal Lesscode model setup for Windows PowerShell 5.1 and PowerShell 7.
[CmdletBinding()]
param([switch]$Status, [switch]$Reasoning, [switch]$Install)
$ErrorActionPreference = 'Stop'

function Select-LesscodeOption([string]$Title, [string[]]$Items) {
    Write-Host "$Title (Up/Down and Enter, or type a number)"
    for ($i = 0; $i -lt $Items.Count; $i++) { Write-Host "  $i  $($Items[$i])" }
    $i = 0
    while ($true) {
        Write-Host -NoNewline ("`r> {0,-45}" -f $Items[$i])
        $key = [Console]::ReadKey($true)
        switch ($key.Key) {
            'UpArrow' { $i = ($i + $Items.Count - 1) % $Items.Count }
            'DownArrow' { $i = ($i + 1) % $Items.Count }
            'Enter' { Write-Host; return $i }
            'Escape' { Write-Host; return -1 }
            default {
                if ($key.KeyChar -match '^[0-9]$' -and [int][string]$key.KeyChar -lt $Items.Count) {
                    Write-Host
                    return [int][string]$key.KeyChar
                }
            }
        }
    }
}

function Read-LesscodeField([string]$Prompt, [switch]$Secret) {
    while ($true) {
        if ($Secret) {
            $secure = Read-Host $Prompt -AsSecureString
            try { $value = [Net.NetworkCredential]::new('', $secure).Password.Trim() }
            finally { $secure.Dispose() }
        } else { $value = (Read-Host $Prompt).Trim() }
        if ($value -and $value -notmatch '[\s#\p{Cc}]|^(YOUR_API_KEY|your-api-key|replace-with-your-key)$') {
            return $value
        }
        Write-Warning 'Enter a value without spaces or #. Do not include Bearer or use a placeholder.'
    }
}

function Test-LesscodeUrl([string]$Value) {
    $uri = $null
    return [Uri]::TryCreate($Value, [UriKind]::Absolute, [ref]$uri) -and $uri.Host -and
        $uri.Port -ne 0 -and -not $uri.UserInfo -and $Value -notmatch '[?#\\\s]' -and
        ($uri.Scheme -eq 'https' -or ($uri.Scheme -eq 'http' -and $uri.IsLoopback))
}

function Save-LesscodeProfile([string[]]$Lines) {
    $dir = Split-Path -Parent $file
    [IO.Directory]::CreateDirectory($dir) | Out-Null
    $pending = Join-Path $dir ([IO.Path]::GetRandomFileName())
    try {
        [IO.File]::WriteAllLines($pending, $Lines, [Text.UTF8Encoding]::new($false))
        Write-Host 'Checking the endpoint and validating the response to a fixed task...'
        $check = [Diagnostics.ProcessStartInfo]::new()
        $check.FileName = $binary
        $check.Arguments = 'check --endpoint-env "' + $pending + '" --max-wait 15'
        $check.UseShellExecute = $false
        $check.RedirectStandardError = $true
        $check.RedirectStandardOutput = $true
        $process = [Diagnostics.Process]::Start($check)
        try {
            $process.BeginOutputReadLine()
            $process.BeginErrorReadLine()
            if (-not $process.WaitForExit(120000)) {
                $process.Kill()
                $process.WaitForExit()
                Write-Warning 'The endpoint check timed out.'
                return $false
            }
            if ($process.ExitCode -ne 0) {
                if ($process.ExitCode -eq 4) { Write-Warning 'The response failed the Lesscode task.' }
                else { Write-Warning 'Check the endpoint, model, key, reasoning and connection.' }
                return $false
            }
        } finally { $process.Dispose() }
        if ([IO.File]::Exists($file)) { [IO.File]::Replace($pending, $file, [NullString]::Value) }
        else { [IO.File]::Move($pending, $file) }
        Write-Host "Response passed the Lesscode task. Saved settings to $file."
        return $true
    } finally { [IO.File]::Delete($pending) }
}

$binary = if ($env:LESSCODE_MODEL_BIN) { $env:LESSCODE_MODEL_BIN } else {
    Join-Path $PSScriptRoot 'lesscode-model.exe'
}
if (-not $env:LESSCODE_MODEL_BIN -and -not [IO.File]::Exists($binary)) {
    $found = Get-Command lesscode-model.exe -CommandType Application -ErrorAction SilentlyContinue
    if ($found) { $binary = $found.Source }
}
$file = if ($env:LESSCODE_MODEL_ENV) { $env:LESSCODE_MODEL_ENV } else {
    Join-Path $env:USERPROFILE '.lesscode/model.env'
}
$settings = @{}
$lines = @()
if ([IO.File]::Exists($file)) {
    $lines = [IO.File]::ReadAllLines($file)
    foreach ($line in $lines) {
        if ($line -match '^\s*LESSCODE_MODEL_(\w+)\s*=\s*([^#]*)') {
            $settings[$Matches[1]] = $Matches[2].Trim()
        }
    }
}
$model = if ($env:LESSCODE_MODEL_NAME) { $env:LESSCODE_MODEL_NAME } else { $settings.NAME }
$level = if ($env:LESSCODE_MODEL_REASONING_EFFORT) { $env:LESSCODE_MODEL_REASONING_EFFORT } else { $settings.REASONING_EFFORT }
$ready = [IO.File]::Exists($binary) -and $settings.NAME -and $settings.API_KEY -and
    $settings.API_STYLE -in 'anthropic','openai' -and (Test-LesscodeUrl $settings.BASE_URL) -and
    $settings.API_KEY -notmatch '^(YOUR_API_KEY|your-api-key|replace-with-your-key)$' -and
    ($model -ne 'glm-5.3' -or -not $level -or $level -in 'low','high','max')
Write-Host 'Discovery, tests and checked refactors work without a model.'
if ($ready) {
    if (-not $level) { $level = 'provider default' }
    Write-Host "Configured model $model. Reasoning $level. Run lesscode-model check for a live test."
} else {
    Write-Warning "Missing model helper or invalid settings at $file. Model generation (regenerate run) is blocked."
}
if ($Status -or ($Install -and $ready)) { return }
if (-not [IO.File]::Exists($binary)) { throw 'Install with LESSCODE_WITH_MODEL=1 or check LESSCODE_MODEL_BIN.' }
if ($env:LESSCODE_MODEL_ENV -or $env:LESSCODE_MODEL_NAME -or $env:LESSCODE_MODEL_REASONING_EFFORT) {
    Write-Warning 'Unset model path, name and effort overrides before configuring the default profile.'
    return
}
if ($Reasoning -and -not $ready) { throw 'Set up the endpoint before changing reasoning.' }
foreach ($path in @((Split-Path -Parent $file), $file)) {
    if ((Test-Path -LiteralPath $path) -and ((Get-Item -Force -LiteralPath $path).Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw 'Refusing to replace a redirected profile.'
    }
}
while ($true) {
    if ($Reasoning) {
        $style = $settings.API_STYLE
        $url = $settings.BASE_URL
    } else {
        $provider = Select-LesscodeOption 'Choose a model API' @(
            'Skip model setup', 'Z.ai GLM-5.3', 'Mistral', 'OpenAI', 'Anthropic Messages',
            'Custom or local OpenAI-compatible', 'Custom or local Anthropic-compatible')
        if ($provider -le 0) { return }
        $style = if ($provider -in 4,6) { 'anthropic' } else { 'openai' }
        $url = @('', 'https://api.z.ai/api/paas/v4', 'https://api.mistral.ai/v1',
            'https://api.openai.com/v1', 'https://api.anthropic.com', '', '')[$provider]
        while (-not (Test-LesscodeUrl $url)) {
            $url = Read-LesscodeField 'Base URL (HTTPS or loopback HTTP, no credentials or query)'
        }
        Write-Host "Endpoint $url"
        $model = if ($provider -eq 1) { 'glm-5.3' } else { Read-LesscodeField 'Model ID' }
    }
    $levels = @('Provider default','none','low','medium','high','xhigh','max')
    if ($model -eq 'glm-5.3') {
        Write-Host 'GLM-5.3 keeps thinking enabled. Press Enter for max.'
        $levels = @('max','high','low','Provider default')
    } elseif ($style -eq 'anthropic') { $levels += 'Thinking token budget' }
    else { $levels += 'minimal' }
    $index = Select-LesscodeOption 'Reasoning / thinking' $levels
    if ($index -lt 0) { return }
    $level = $levels[$index]
    if ($level -eq 'Thinking token budget') {
        [uint32]$tokens = 0
        do { $raw = Read-Host 'Thinking tokens (positive integer)' }
        until ([uint32]::TryParse($raw, [ref]$tokens) -and $tokens -gt 0)
        $level = [string]$tokens
    }
    if ($Reasoning) {
        $candidate = @($lines | Where-Object { $_ -notmatch '^\s*LESSCODE_MODEL_REASONING_EFFORT\s*=' })
    } else {
        $secret = Read-LesscodeField 'Paste API key without Bearer (hidden), then press Enter' -Secret
        $candidate = @("LESSCODE_MODEL_API_STYLE=$style","LESSCODE_MODEL_BASE_URL=$url",
            "LESSCODE_MODEL_NAME=$model","LESSCODE_MODEL_API_KEY=$secret")
    }
    if ($level -ne 'Provider default') { $candidate += "LESSCODE_MODEL_REASONING_EFFORT=$level" }
    Write-Host "Check $model at $url with reasoning $level. Up to three calls may incur charges."
    if ((Read-Host "Send the test and save to $file on success? [y/N]") -notin 'y','yes') { return }
    if (Save-LesscodeProfile $candidate) { return }
    Write-Host 'Settings unchanged. Retry or press Escape to cancel.'
}
