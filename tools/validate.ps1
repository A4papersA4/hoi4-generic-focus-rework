[CmdletBinding()]
param([switch]$WarningsAsErrors, [string]$VanillaRoot, [string]$PayloadRoot, [string[]]$ScopeFiles)
. (Join-Path $PSScriptRoot 'common.ps1')
if (!$VanillaRoot) { $VanillaRoot = $GameRoot }
if (!$PayloadRoot) { $PayloadRoot = $RepoRoot }
$report = New-ReportPath 'validate'
$issues = New-Object 'System.Collections.Generic.List[string]'
$defs = @{}
$refs = New-Object 'System.Collections.Generic.List[object]'
$loc = @{ english = @{}; simp_chinese = @{} }
$modifiers = @{}
$eventTypes = @('country_event', 'news_event', 'state_event', 'unit_leader_event', 'operative_event')
$tokens = [regex]'#[^\r\n]*|"(?:\\[^\r\n]|[^"\\\r\n])*"|["{}=<>]|\n|[^\s"{}=<>#]+'

function Issue($Level, $At, $Message) { $issues.Add("[$Level] $At $Message") }
function Add-Definition($Kind, $Key, $At) {
    $index = "$Kind/$Key"
    if ($defs.ContainsKey($index)) { Issue ERROR $At "重复定义 $index，首次位于 $($defs[$index])" }
    else { $defs[$index] = $At }
}
function Reference($Kind, $Key, $At, $Owner) {
    if ($Key -match '^[\w.-]+$') { $refs.Add(@{ Kind = $Kind; Key = $Key; At = $At; Owner = $Owner }) }
}

function Read-BlockTree($Entry) {
    $stack = New-Object 'System.Collections.Generic.Stack[object]'
    $root = @{ Key = ''; Line = 1; Items = New-Object 'System.Collections.Generic.List[object]' }
    $node = $root
    $line = 1
    $pending = $null
    $assignment = $null
    foreach ($match in $tokens.Matches([IO.File]::ReadAllText($Entry.Path, $Utf8))) {
        $token = $match.Value
        if ($token -eq [string][char]10) { $line++; continue }
        if ($token.StartsWith('#')) { continue }
        switch ($token) {
            '=' { $assignment = $pending; $pending = $null }
            '{' {
                $block = @{ Key = [string]$assignment.Value; Line = $line; Items = New-Object 'System.Collections.Generic.List[object]' }
                $node.Items.Add($block)
                $stack.Push($node)
                $node = $block
                $assignment = $null
                $pending = $null
            }
            '}' {
                if ($stack.Count) { $node = $stack.Pop() }
                else { Issue ERROR ($Entry.Name + ':' + $line) '多余的 }' }
                $pending = $null
                $assignment = $null
            }
            '"' { Issue ERROR ($Entry.Name + ':' + $line) '未闭合的字符串' }
            default {
                if (!$token.StartsWith('"') -and $token -match '/\*|\*/') {
                    Issue WARN ($Entry.Name + ':' + $line) '疑似不受支持的块注释'
                }
                if ($assignment) {
                    $node.Items.Add(@{ Key = $assignment.Value; Value = $token.Trim('"'); Line = $assignment.Line })
                    $assignment = $null
                    $pending = $null
                } else { $pending = @{ Value = $token.Trim('"'); Line = $line } }
            }
        }
    }
    while ($stack.Count) {
        Issue ERROR ($Entry.Name + ':' + $node.Line) '未闭合的 {'
        $node = $stack.Pop()
    }
    $root
}

function Inspect-Blocks($Node, $Name, $Depth) {
    $at = $Name + ':' + $Node.Line
    $id = $null
    if ($Node.Key -in ($eventTypes + @('focus_tree', 'focus', 'shared_focus', 'joint_focus'))) {
        foreach ($field in $Node.Items) {
            if ($field.Key -eq 'id' -and $field.Value) { $id = $field; break }
        }
    }
    if ($Node.Key -in $eventTypes -and $id) {
        if ($Depth -eq 1 -and $Name -like 'events/*') {
            Add-Definition event $id.Value $at
            foreach ($field in $Node.Items) {
                if ($field.Key -in @('title', 'desc') -and $field.Value) { Reference loc $field.Value ($Name + ':' + $field.Line) }
                if ($field.Key -in @('desc', 'option') -and $field.Items) {
                    foreach ($label in $field.Items) {
                        if ($label.Key -in @('name', 'text')) { Reference loc $label.Value ($Name + ':' + $label.Line) }
                    }
                }
            }
        } else { Reference event $id.Value ($Name + ':' + $id.Line) }
    }
    if ($id -and $Name -like 'common/national_focus/*') {
        if ($Depth -eq 1 -and $Node.Key -eq 'focus_tree') { Add-Definition tree $id.Value $at }
        if (($Depth -eq 1 -and $Node.Key -in @('shared_focus', 'joint_focus')) -or ($Depth -eq 2 -and $Node.Key -eq 'focus')) {
            Add-Definition focus $id.Value $at
            $label = $id.Value
            foreach ($field in $Node.Items) {
                if ($field.Key -eq 'text' -and $field.Value) { $label = $field.Value }
                if ($field.Key -eq 'prerequisite') {
                    foreach ($link in $field.Items) {
                        if ($link.Key -eq 'focus') { Reference focus $link.Value ($Name + ':' + $link.Line) $id.Value }
                    }
                }
            }
            Reference loc $label $at
        }
    }
    $dynamic = $Depth -eq 1 -and $Name -like 'common/dynamic_modifiers/*'
    $ideaModifier = $Depth -eq 4 -and $Node.Key -eq 'modifier' -and $Name -like 'common/ideas/*'
    if ($Node.Key) {
        if ($Depth -eq 1 -and $Name -match '^common/(dynamic_modifiers|scripted_effects|scripted_triggers)/') { Add-Definition $Matches[1] $Node.Key $at }
        if ($Depth -eq 2 -and $Name -like 'common/opinion_modifiers/*') { Add-Definition opinion_modifier $Node.Key $at }
        if ($Depth -eq 1 -and $Name -like 'common/decisions/categories/*') { Add-Definition category $Node.Key $at }
        if ($Depth -eq 2 -and $Name -like 'common/decisions/*' -and $Name -notlike 'common/decisions/categories/*') { Add-Definition decision $Node.Key $at }
        if ($Depth -eq 3 -and $Name -like 'common/ideas/*') { Add-Definition idea $Node.Key $at }
    }
    foreach ($item in $Node.Items) {
        if ($item.ContainsKey('Items')) { Inspect-Blocks $item $Name ($Depth + 1) }
        elseif ($item.Key -in $eventTypes) { Reference event $item.Value ($Name + ':' + $item.Line) }
        elseif ($item.Key -in @('custom_effect_tooltip', 'custom_trigger_tooltip', 'custom_modifier_tooltip', 'custom_tooltip')) {
            Reference loc $item.Value ($Name + ':' + $item.Line)
        }
        if (($dynamic -or $ideaModifier) -and $modifiers.Count -and $item.Key -and
            !($dynamic -and $item.Key -in @('enable', 'remove_trigger', 'icon', 'custom_modifier_tooltip')) -and !$modifiers.ContainsKey($item.Key) -and !(($dynamic -and $vanillaDynamic.ContainsKey($item.Key)) -or ($ideaModifier -and $vanillaIdea.ContainsKey($item.Key)))) {
            Issue WARN ($Name + ':' + $item.Line) "修正参数 $($item.Key) 未见于本机修正表"
        }
    }
}

function Read-Localisation($Entry) {
    $bytes = [IO.File]::ReadAllBytes($Entry.Path)
    if ($bytes.Length -lt 3 -or $bytes[0] -ne 239 -or $bytes[1] -ne 187 -or $bytes[2] -ne 191) {
        Issue ERROR ($Entry.Name + ':1') '缺少 UTF-8 BOM'
    }
    $language = $null
    $expected = ($Entry.Name -split '/')[1]
    $number = 0
    foreach ($line in ($Utf8.GetString($bytes).TrimStart([char]0xFEFF) -split '\r?\n')) {
        $number++
        if ($line -match '^\s*(?:#|$)') { continue }
        $at = $Entry.Name + ':' + $number
        if (!$language) {
            if ($line -notmatch '^\s*l_(\w+):\s*(?:#.*)?$') { Issue ERROR $at '缺少语言头'; return }
            $language = $Matches[1]
            if ($expected -in @('english', 'simp_chinese') -and $language -ne $expected) { Issue ERROR $at "语言头应为 l_$expected" }
            if (!$loc.ContainsKey($language)) { $loc[$language] = @{} }
            continue
        }
        if ($line -notmatch '^\s+([\w.-]+):\d*\s+"((?:\\.|[^"\\])*)"\s*(?:#.*)?$') {
            Issue ERROR $at '无效的本地化键行或引号'
            continue
        }
        $key = $Matches[1]
        $value = $Matches[2]
        if ($loc[$language].ContainsKey($key)) { Issue ERROR $at "重复本地化 $key，首次位于 $($loc[$language][$key])" }
        else { $loc[$language][$key] = $at }
        if ([string]::IsNullOrWhiteSpace($value)) { Issue WARN $at "本地化空值 $key" }
    }
    if (!$language) { Issue ERROR ($Entry.Name + ':1') '缺少语言头' }
}

function Find-VanillaKeys($Folder, $Filter, $Pattern, $Needed) {
    if (!$Needed.Count -or !(Test-Path -LiteralPath $Folder -PathType Container)) { return }
    foreach ($file in Get-ChildItem -LiteralPath $Folder -Recurse -File -Filter $Filter) {
        foreach ($match in [regex]::Matches([IO.File]::ReadAllText($file.FullName), $Pattern)) {
            $Needed.Remove($match.Groups[1].Value)
        }
        if (!$Needed.Count) { break }
    }
}

$modifierDoc = Join-Path $VanillaRoot 'documentation\modifiers_documentation.md'
if (Test-Path -LiteralPath $modifierDoc -PathType Leaf) {
    foreach ($match in [regex]::Matches([IO.File]::ReadAllText($modifierDoc), '(?m)^\* \[([\w.-]+)\]\(#')) {
        $modifiers[$match.Groups[1].Value] = $true
    }
}
if (!$modifiers.Count) { Issue WARN $modifierDoc '原版修正表不可用，跳过参数名检查' }
else {
    foreach ($root in @($VanillaRoot, $PayloadRoot)) {
        $folder = Join-Path $root 'common\modifier_definitions'
        if (!(Test-Path -LiteralPath $folder -PathType Container)) { continue }
        foreach ($file in Get-ChildItem -LiteralPath $folder -Recurse -File -Filter '*.txt') {
            foreach ($match in [regex]::Matches([IO.File]::ReadAllText($file.FullName), '(?m)^\s*([\w.-]+)\s*=\s*\{')) {
                $modifiers[$match.Groups[1].Value] = $true
            }
        }
    }
}
# Scope-specific evidence from installed vanilla scripts, not arbitrary assignments.
$vanillaDynamic = @{}
$vanillaIdea = @{}
function Collect-VanillaModifierFields($Node, $Depth, $Kind, $Index) {
    if (($Kind -eq 'dynamic' -and $Depth -eq 1) -or
        ($Kind -eq 'idea' -and $Depth -eq 4 -and $Node.Key -eq 'modifier')) {
        foreach ($item in $Node.Items) {
            if (!$item.ContainsKey('Items') -and $item.Key -match '^[\w.-]+$') { $Index[$item.Key] = $true }
        }
    }
    foreach ($item in $Node.Items) {
        if ($item.ContainsKey('Items')) { Collect-VanillaModifierFields $item ($Depth + 1) $Kind $Index }
    }
}
function Get-VanillaModifierEvidence {
    # Keep vanilla parser diagnostics separate from MOD diagnostics.
    $issues = New-Object 'System.Collections.Generic.List[string]'
    $files = @()
    foreach ($kind in @('dynamic_modifiers','ideas')) {
        $dir = Join-Path $VanillaRoot ('common\' + $kind)
        if (Test-Path -LiteralPath $dir -PathType Container) {
            $files += @(Get-ChildItem -LiteralPath $dir -Filter '*.txt' -File -Recurse | Sort-Object FullName)
        }
    }
    $stamp = @('scope-evidence-v1', $VanillaRoot) + @($files | ForEach-Object { "$($_.FullName)|$($_.Length)|$($_.LastWriteTimeUtc.Ticks)" })
    $sha = [Security.Cryptography.SHA256]::Create()
    try { $fingerprint = [Convert]::ToBase64String($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes(($stamp -join "`n")))) } finally { $sha.Dispose() }
    $cache = Join-Path $RepoRoot '__logs\vanilla-modifier-evidence-v1.json'
    try {
        if (Test-Path -LiteralPath $cache) {
            $saved = [IO.File]::ReadAllText($cache) | ConvertFrom-Json
            if ($saved.fingerprint -ceq $fingerprint) {
                foreach ($key in $saved.dynamic) { if ($key) { $vanillaDynamic[$key] = $true } }
                foreach ($key in $saved.idea) { if ($key) { $vanillaIdea[$key] = $true } }
                return
            }
        }
    } catch { Write-Verbose 'Modifier evidence cache unavailable; rebuilding.' }
    foreach ($file in $files) {
        $kind = if ($file.FullName.StartsWith((Join-Path $VanillaRoot 'common\dynamic_modifiers'), [StringComparison]::OrdinalIgnoreCase)) { 'dynamic' } else { 'idea' }
        $index = if ($kind -eq 'dynamic') { $vanillaDynamic } else { $vanillaIdea }
        try {
            $issues.Clear()
            $tree = Read-BlockTree @{ Path = $file.FullName; Name = $file.FullName }
            if (!@($issues | Where-Object { $_ -like '[[]ERROR]*' }).Count) { Collect-VanillaModifierFields $tree 0 $kind $index }
        } catch { Write-Verbose ('Skipped vanilla evidence file: ' + $file.FullName) }
    }
    try {
        $json = @{ fingerprint = $fingerprint; dynamic = @($vanillaDynamic.Keys | Sort-Object); idea = @($vanillaIdea.Keys | Sort-Object) } | ConvertTo-Json -Compress
        $temp = $cache + '.' + $PID + '.tmp'
        [IO.File]::WriteAllText($temp, $json, $Utf8)
        Move-Item -LiteralPath $temp -Destination $cache -Force
    } catch { Write-Verbose 'Modifier evidence cache could not be saved.' }
}
Get-VanillaModifierEvidence

$entries = @(Get-PayloadEntries $PayloadRoot -IncludeScratch | Sort-Object Name)
foreach ($entry in $entries) {
    try {
        $extension = [IO.Path]::GetExtension($entry.Name)
        if ($entry.Name -like 'localisation/*.yml') { Read-Localisation $entry }
        elseif ($extension -in @('.txt', '.gfx', '.gui', '.asset', '.mod')) { Inspect-Blocks (Read-BlockTree $entry) $entry.Name 0 }
        elseif ($extension -in $ScratchExtensions) { Issue WARN ($entry.Name + ':1') '运行目录中存在临时文件，同步会排除' }
    } catch [Text.DecoderFallbackException] { Issue ERROR ($entry.Name + ':1') 'UTF-8 解码失败' }
}
foreach ($kind in @('event', 'focus')) {
    $pending = @{}
    foreach ($ref in $refs | Where-Object { $_.Kind -eq $kind }) {
        if ($ref.Key -eq $ref.Owner) { Issue ERROR $ref.At "国策前置引用自身 $($ref.Key)" }
        if (!$defs.ContainsKey("$kind/$($ref.Key)") -and !$pending.ContainsKey($ref.Key)) { $pending[$ref.Key] = $ref }
    }
    $folder = if ($kind -eq 'event') { 'events' } else { 'common\national_focus' }
    Find-VanillaKeys (Join-Path $VanillaRoot $folder) '*.txt' '(?m)(?:^|[{ \t])id[ \t]*=[ \t]*"?([\w.-]+)' $pending
    foreach ($ref in $pending.Values) { Issue WARN $ref.At "未找到 $kind 引用 $($ref.Key)，核对 DLC 和加载范围" }
}
foreach ($language in @('english', 'simp_chinese')) {
    $pending = @{}
    $other = if ($language -eq 'english') { 'simp_chinese' } else { 'english' }
    foreach ($key in $loc[$other].Keys) {
        if (!$loc[$language].ContainsKey($key)) { $pending[$key] = $loc[$other][$key] }
    }
    foreach ($ref in $refs | Where-Object { $_.Kind -eq 'loc' }) {
        if (!$loc[$language].ContainsKey($ref.Key) -and !$pending.ContainsKey($ref.Key)) { $pending[$ref.Key] = $ref.At }
    }
    Find-VanillaKeys (Join-Path $VanillaRoot "localisation\$language") '*.yml' '(?m)^\s*([\w.-]+):\d*\s+"' $pending
    foreach ($key in ($pending.Keys | Sort-Object)) { Issue WARN $pending[$key] "缺少 $language 本地化 $key" }
}
$errors = @($issues | Where-Object { $_ -like '[[]ERROR]*' }).Count
$warnings = $issues.Count - $errors
$summary = "静态校验：$errors 错误，$warnings 警告；扫描 $($entries.Count) 个运行目录文件。"
[IO.File]::WriteAllLines($report, [string[]](@($summary) + $issues.ToArray()), $Utf8)
Write-Host "$summary 日志 $report"
$blockingScope = $issues.ToArray()
if ($ScopeFiles.Count) {
    $paths = $ScopeFiles | ForEach-Object { [regex]::Escape($_.Replace('\', '/')) }
    $pattern = '(?:^\[(?:ERROR|WARN)\] |位于 )(?:' + ($paths -join '|') + '):\d+\b'
    $blockingScope = @($blockingScope | Where-Object { $_ -match $pattern })
    Write-Host "发布范围相关诊断 $($blockingScope.Count) 条；完整诊断见日志。"
}
$blockingScope | Select-Object -First 8 | Write-Host
if (@($blockingScope | Where-Object { $_ -like '[[]ERROR]*' }).Count -or
    ($WarningsAsErrors -and $blockingScope.Count)) { exit 1 }
exit 0
