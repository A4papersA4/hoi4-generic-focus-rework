$ErrorActionPreference = 'Stop'
$RepoRoot = Split-Path -Parent $PSScriptRoot
$GameRoot = 'E:\SteamLibrary\steamapps\common\Hearts of Iron IV'
$UserGameRoot = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Paradox Interactive\Hearts of Iron IV'
$SteamStageRoot = Join-Path $UserGameRoot 'ccc-steam-staging\common_country_change'
$PayloadDirectories = @('common', 'events', 'gfx', 'history', 'interface', 'localisation')
$PayloadFiles = @('descriptor.mod', 'thumbnail.png')
$ScratchExtensions = @('.bak', '.orig', '.tmp', '.old', '.log', '.rej', '.swp', '.py', '.ps1', '.pyc')
$Utf8 = New-Object System.Text.UTF8Encoding($false, $true)

function New-ReportPath([string]$Name) {
    $folder = Join-Path $RepoRoot '__logs'
    [void][IO.Directory]::CreateDirectory($folder)
    Join-Path $folder ('{0}-{1}-{2}.log' -f $Name, (Get-Date -Format 'yyyyMMdd-HHmmss-fff'), $PID)
}

function Get-PlainFiles([string]$Root) {
    $item = Get-Item -LiteralPath $Root -Force
    if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
        throw "不支持重解析点 $Root"
    }
    if (!$item.PSIsContainer) { $item; return }
    foreach ($child in Get-ChildItem -LiteralPath $Root -Force) {
        if ($child.Attributes -band [IO.FileAttributes]::ReparsePoint) {
            throw "不支持重解析点 $($child.FullName)"
        }
        if ($child.PSIsContainer) { Get-PlainFiles $child.FullName }
        else { $child }
    }
}

function Get-RelativeName([string]$Root, [string]$Path) {
    $Path.Substring($Root.Length + 1).Replace('\', '/')
}

function Get-PayloadEntries([string]$Root, [switch]$IncludeScratch) {
    foreach ($name in ($PayloadDirectories + $PayloadFiles)) {
        $path = Join-Path $Root $name
        if (!(Test-Path -LiteralPath $path)) { continue }
        foreach ($file in Get-PlainFiles $path) {
            if (!$IncludeScratch -and ($file.Extension -in $ScratchExtensions -or
                $file.Name -in @('Thumbs.db', 'desktop.ini', '.DS_Store') -or $file.Name.StartsWith('~$'))) { continue }
            [pscustomobject]@{ Path = $file.FullName; Name = Get-RelativeName $Root $file.FullName }
        }
    }
}
