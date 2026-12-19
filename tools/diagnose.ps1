[CmdletBinding()]
param([string]$LogPath, [ValidateRange(0, 1000000)][int]$AfterLine = 0)

. (Join-Path $PSScriptRoot 'common.ps1')
if (!$LogPath) { $LogPath = Join-Path $UserGameRoot 'logs\error.log' }
$log = Get-Item -LiteralPath $LogPath
$report = New-ReportPath 'diagnose'
$scripts = @{}
$symbols = @{}
$pathPattern = [regex]'(?i)(?<![\w./\\-])(?:common|events|history|interface|localisation)[\\/][^:"''\r\n]+?\.(?:txt|gui|gfx|asset|yml)\b'
$linePattern = [regex]'(?i)(?:near\s+)?line\s*:?\s*(\d+)'
foreach ($entry in Get-PayloadEntries $RepoRoot) {
    if ($entry.Name -notmatch '\.(?:txt|gui|gfx|asset|yml)$') { continue }
    $scripts[$entry.Name] = @([IO.File]::ReadAllLines($entry.Path))
    for ($n = 0; $n -lt $scripts[$entry.Name].Count; $n++) {
        $line = $scripts[$entry.Name][$n]
        if ($line -match '^\s*([\w.-]+):\d*\s+"' -or $line -match '^\s*id\s*=\s*"?([\w.-]+)' -or
            $line -match '^\s*([\w.-]+)\s*=\s*\{') {
            $symbol = $Matches[1]
            if (!$symbols.ContainsKey($symbol)) { $symbols[$symbol] = New-Object 'System.Collections.Generic.List[string]' }
            $symbols[$symbol].Add(('{0}:{1}' -f $entry.Name, ($n + 1)))
        }
    }
}
$direct = 0
$candidate = 0
$unresolved = 0
$number = 0
$output = New-Object 'System.Collections.Generic.List[string]'
$output.Add("日志 $($log.FullName) | 修改时间 $($log.LastWriteTime) | 起始偏移 $AfterLine")
$output.Add('路径命中表示当前工作树存在同名文件。若文件在本次启动后变动，行号可能偏移。')
$stream = [IO.File]::Open($log.FullName, 'Open', 'Read', 'ReadWrite,Delete')
try {
    $reader = New-Object IO.StreamReader($stream, $Utf8, $true)
    try {
        while (($message = $reader.ReadLine()) -ne $null) {
            $number++
            if ($number -le $AfterLine -or !$message.Trim()) { continue }
            $matchesByPath = @($pathPattern.Matches($message) | ForEach-Object { $_.Value.Replace('\', '/') } | Select-Object -Unique)
            $hints = New-Object 'System.Collections.Generic.List[string]'
            foreach ($path in $matchesByPath) {
                if (!$scripts.ContainsKey($path)) { continue }
                $sourceLine = 0
                $lineMatch = $linePattern.Match($message)
                if ($lineMatch.Success) { [void][int]::TryParse($lineMatch.Groups[1].Value, [ref]$sourceLine) }
                $hints.Add(('{0}:{1}' -f $path, $sourceLine))
                if ($sourceLine -ge 1 -and $sourceLine -le $scripts[$path].Count) {
                    $hints.Add('    ' + $scripts[$path][$sourceLine - 1].Trim())
                }
            }
            if ($hints.Count) { $direct++; $label = '路径' }
            else {
                foreach ($token in [regex]::Matches($message, '["'']([\w.-]{4,})["'']|(?<![\w.])([A-Za-z_]\w*\.\d+)(?![\w.])')) {
                    $key = $token.Value.Trim('"').Trim("'")
                    if ($symbols.ContainsKey($key) -and $symbols[$key].Count -le 8) {
                        $hints.Add("$key => " + ($symbols[$key] -join ', '))
                    }
                }
                if ($hints.Count) { $candidate++; $label = '候选' }
                else { $unresolved++; $label = '未定位' }
            }
            $output.Add(('[{0}] error.log:{1} {2}' -f $label, $number, $message))
            foreach ($hint in $hints) { $output.Add('  ' + $hint) }
        }
    } finally { $reader.Dispose() }
} finally { $stream.Dispose() }
$summary = "日志扫描到第 $number 行：路径命中 $direct，符号候选 $candidate，未定位 $unresolved。"
$output.Add($summary)
[IO.File]::WriteAllLines($report, $output, $Utf8)
Write-Host "$summary 报告 $report"
