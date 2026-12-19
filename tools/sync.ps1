[CmdletBinding(SupportsShouldProcess, ConfirmImpact = 'High')]
param([switch]$SteamStage, [switch]$AllowValidationErrors, [switch]$Prune, [switch]$WarningsAsErrors, [string]$TestDeployment, [string[]]$Files)

. (Join-Path $PSScriptRoot 'common.ps1')
if ($AllowValidationErrors -and (!$SteamStage -or $WarningsAsErrors)) {
    throw '-AllowValidationErrors 仅适用于 Steam 暂存，且不能与 -WarningsAsErrors 同用。'
}
if (!$SteamStage -and !$TestDeployment) {
    if ($Prune -or $Files.Count -or $WarningsAsErrors) { throw '日常开发直接使用工作树。请用 validate.ps1 检查，或明确指定 -SteamStage 准备发布。' }
    Write-Host 'HOI4 直接读取 Git 工作树。Steam 发布暂存请明确指定 -SteamStage。'
    return
}
if ($SteamStage -and $TestDeployment) { throw '-SteamStage 与 -TestDeployment 必须分别使用。' }
$destination = $SteamStageRoot
$backupRoot = Join-Path $UserGameRoot 'ccc-sync-backups'
if ($TestDeployment) {
    if ($TestDeployment -notmatch '^test-[a-zA-Z0-9-]+$') { throw '测试目录名称必须匹配 test-*，且只使用 ASCII 字母、数字和连字符。' }
    $destination = Join-Path $RepoRoot "__logs\sync-fixtures\$TestDeployment\deployed"
    $backupRoot = Join-Path $RepoRoot "__logs\sync-fixtures\$TestDeployment\backups"
}
function Assert-PlainAncestors([string]$Path) {
    for ($current = $Path; $current; $current = Split-Path -Parent $current) {
        if (!(Test-Path -LiteralPath $current)) { continue }
        $item = Get-Item -LiteralPath $current -Force
        if (!$item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
            throw "目标路径必须使用普通目录 $current"
        }
    }
}
function Get-Manifest($Entries) {
    $manifest = @{}
    foreach ($entry in $Entries) {
        $manifest[$entry.Name] = (Get-FileHash -LiteralPath $entry.Path -Algorithm SHA256).Hash
    }
    return $manifest
}
function Get-TreeManifest([string]$Root) {
    if (!(Test-Path -LiteralPath $Root)) { return @{} }
    $entries = foreach ($file in Get-PlainFiles $Root) {
        @{ Name = Get-RelativeName $Root $file.FullName; Path = $file.FullName }
    }
    Get-Manifest $entries
}
function Assert-Manifest($Expected, $Actual, $Context) {
    if ($Expected.Count -ne $Actual.Count) { throw "$Context 文件数量不一致。" }
    foreach ($name in $Expected.Keys) {
        if ($Expected[$name] -cne $Actual[$name]) { throw "$Context SHA256 不一致 $name" }
    }
}
function Record([string]$Message) {
    [IO.File]::AppendAllText($report, "$Message" + [Environment]::NewLine, $Utf8)
}

Assert-PlainAncestors $destination
Assert-PlainAncestors $backupRoot
$report = New-ReportPath 'sync'
$entries = @(Get-PayloadEntries $RepoRoot)
$source = Get-Manifest $entries
if (!$source.ContainsKey('descriptor.mod') -or !$source.ContainsKey('thumbnail.png')) { throw '仓库部署清单缺少 descriptor.mod 或 thumbnail.png。' }
$destinationExists = Test-Path -LiteralPath $destination -PathType Container
$before = Get-TreeManifest $destination
if ($Files.Count) {
    if ($Prune -or !$destinationExists -or !$before.ContainsKey('descriptor.mod')) {
        throw '按文件同步需要已有部署，且不能同时使用 -Prune。'
    }
    $selected = @{}
    foreach ($file in $Files) {
        $name = $file.Replace('\', '/')
        if (!$source.ContainsKey($name)) { throw "仓库部署清单中没有文件 $file" }
        $selected[$name] = $true
    }
    $entries = @($entries | Where-Object { $selected.ContainsKey($_.Name) })
    $Files = @($entries | ForEach-Object { $_.Name })
    $selectedSource = Get-Manifest $entries
    $source = $before.Clone()
    foreach ($name in $selectedSource.Keys) { $source[$name] = $selectedSource[$name] }
    $entries += @(foreach ($name in $before.Keys) {
        if (!$selected.ContainsKey($name)) {
            @{ Name = $name; Path = Join-Path $destination $name }
        }
    })
}
$added = @($source.Keys | Where-Object { !$before.ContainsKey($_) } | Sort-Object)
$changed = @($source.Keys | Where-Object { $before.ContainsKey($_) -and $before[$_] -cne $source[$_] } | Sort-Object)
$extra = @($before.Keys | Where-Object { !$source.ContainsKey($_) } | Sort-Object)
Record "目标 $destination"
foreach ($name in $added) { Record "新增 $name $($source[$name])" }
foreach ($name in $changed) { Record "覆盖 $name $($before[$name]) -> $($source[$name])" }
foreach ($name in $extra) { Record "仅目标存在 $name $($before[$name])" }
Write-Host "同步清单：新增 $($added.Count)，覆盖 $($changed.Count)，仅目标存在 $($extra.Count)。日志 $report"
$validator = Join-Path $PSScriptRoot 'validate.ps1'
& $validator -ScopeFiles $Files -WarningsAsErrors:$WarningsAsErrors
if ($LASTEXITCODE -ne 0) {
    Record "静态检查失败，退出码 $LASTEXITCODE。"
    if (!$AllowValidationErrors -or $LASTEXITCODE -ne 1) { exit 1 }
    Write-Warning 'Steam 暂存保留上述静态诊断。请在上传前审核完整报告。'
}
if ($extra.Count -and !$Prune) {
    Record '存在仅目标文件，已停止。'
    if ($WhatIfPreference) { return }
    throw '目标存在额外文件。先查阅同步日志，确认后可使用 -Prune 将这些文件随旧目录保留在备份中。'
}
if (!$added.Count -and !$changed.Count -and !$extra.Count) { Write-Host 'SHA256 清单一致。'; return }
if (!$PSCmdlet.ShouldProcess($destination, "备份并替换 MOD（覆盖 $($changed.Count)，移出仅目标文件 $($extra.Count)）")) { return }

[void][IO.Directory]::CreateDirectory($backupRoot)
$lock = [IO.File]::Open((Join-Path $backupRoot 'sync.lock'), 'OpenOrCreate', 'ReadWrite', 'None')
$operation = Join-Path $backupRoot ('{0}-{1}' -f (Get-Date -Format 'yyyyMMdd-HHmmss'), [guid]::NewGuid().ToString('N'))
$stage = Join-Path $operation 'stage'
$backup = Join-Path $operation 'previous'
$oldMoved = $false
$newMoved = $false
$attempted = New-Object 'System.Collections.Generic.List[string]'
try {
    [void][IO.Directory]::CreateDirectory($stage)
    [void][IO.Directory]::CreateDirectory((Split-Path -Parent $destination))
    Record "事务目录 $operation"
    foreach ($entry in $entries) {
        $copy = Join-Path $stage $entry.Name
        [void][IO.Directory]::CreateDirectory((Split-Path -Parent $copy))
        [IO.File]::Copy($entry.Path, $copy)
    }
    Assert-Manifest $source (Get-TreeManifest $stage) '暂存'
    if ($Files.Count) {
        & $validator -PayloadRoot $stage -ScopeFiles $Files -WarningsAsErrors:$WarningsAsErrors
        if ($LASTEXITCODE -ne 0 -and (!$AllowValidationErrors -or $LASTEXITCODE -ne 1)) { throw '暂存部署的静态检查未通过。' }
        $currentSource = @(Get-PayloadEntries $RepoRoot | Where-Object { $selected.ContainsKey($_.Name) })
        Assert-Manifest $selectedSource (Get-Manifest $currentSource) '所选源文件在预检后发生变化'
    } else {
        Assert-Manifest $source (Get-Manifest @(Get-PayloadEntries $RepoRoot)) '源目录在预检后发生变化'
    }
    if ($destinationExists -ne (Test-Path -LiteralPath $destination -PathType Container)) { throw '目标目录在预检后发生变化。' }
    Assert-Manifest $before (Get-TreeManifest $destination) '目标目录在预检后发生变化'
    if ($Files.Count) {
        [void][IO.Directory]::CreateDirectory($backup)
        $expectedBackup = @{}
        foreach ($name in $changed) {
            $path = Join-Path $backup $name
            [void][IO.Directory]::CreateDirectory((Split-Path -Parent $path))
            [IO.File]::Copy((Join-Path $destination $name), $path)
            $expectedBackup[$name] = $before[$name]
        }
        Assert-Manifest $expectedBackup (Get-TreeManifest $backup) '备份'
        foreach ($name in ($changed + $added)) {
            $target = Join-Path $destination $name
            $copy = Join-Path $stage $name
            if ($before.ContainsKey($name)) {
                if ((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -cne $before[$name]) {
                    throw "发布前目标文件发生变化 $name"
                }
                $attempted.Add($name)
                [IO.File]::Replace($copy, $target, [NullString]::Value)
            } else {
                [void][IO.Directory]::CreateDirectory((Split-Path -Parent $target))
                [IO.File]::Move($copy, $target)
                $attempted.Add($name)
            }
        }
    } else {
        if ($destinationExists) {
            [IO.Directory]::Move($destination, $backup)
            $oldMoved = $true
            Assert-Manifest $before (Get-TreeManifest $backup) '备份'
        }
        [IO.Directory]::Move($stage, $destination)
        $newMoved = $true
    }
    Assert-Manifest $source (Get-TreeManifest $destination) '部署'
    Record "部署验证完成。事务目录 $operation"
    Write-Host "已发布 $($added.Count + $changed.Count) 个文件，目标清单共 $($source.Count) 个文件通过 SHA256 校验。事务目录 $operation"
} catch {
    $failure = $_
    try {
        for ($i = $attempted.Count - 1; $i -ge 0; $i--) {
            $name = $attempted[$i]
            $target = Join-Path $destination $name
            $hash = $null
            if (Test-Path -LiteralPath $target -PathType Leaf) {
                $hash = (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash
            }
            if ($hash -ceq $before[$name]) { continue }
            if ($hash -and $hash -cne $source[$name]) { throw "回滚时检测到外部修改 $name" }
            $recovery = Join-Path $operation ("recovery\" + $name)
            [void][IO.Directory]::CreateDirectory((Split-Path -Parent $recovery))
            if (!$before.ContainsKey($name)) {
                [IO.File]::Move($target, $recovery)
            } else {
                [IO.File]::Copy((Join-Path $backup $name), $recovery)
                if ($hash) { [IO.File]::Replace($recovery, $target, [NullString]::Value) }
                else { [IO.File]::Move($recovery, $target) }
            }
        }
        if ($attempted.Count) { Assert-Manifest $before (Get-TreeManifest $destination) '回滚' }
        if ($newMoved) { [IO.Directory]::Move($destination, (Join-Path $operation 'failed')) }
        if ($oldMoved) {
            [IO.Directory]::Move($backup, $destination)
            Assert-Manifest $before (Get-TreeManifest $destination) '回滚'
        }
        Record "已恢复同步前状态。事务目录 $operation。失败原因 $failure"
    } catch {
        Record "回滚失败。事务目录 $operation。原始错误 $failure。回滚错误 $_"
        throw "同步和回滚均失败，检查 $operation 与 $report。原始错误 $failure。回滚错误 $_"
    }
    throw $failure
} finally { $lock.Dispose() }
