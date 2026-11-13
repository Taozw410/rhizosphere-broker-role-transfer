$ErrorActionPreference = "Stop"

$renv = "D:\bioenv\envs\riz16s"
$rscript = Join-Path $renv "Lib\R\bin\Rscript.exe"
$script = "D:\CodexWork\mic-re\scripts\build_study_role_matrix.R"
$logdir = "D:\CodexWork\mic-re\out_analysis\broker_transfer\logs"
New-Item -ItemType Directory -Path $logdir -Force | Out-Null

$env:PATH = "$renv\Library\bin;$renv\Lib\R\bin;$env:PATH"
foreach ($shard in 2..4) {
    $stdout = Join-Path $logdir ("full_shard{0}.log" -f $shard)
    $stderr = Join-Path $logdir ("full_shard{0}.err.log" -f $shard)
    & $rscript $script "$shard" "4" "full" 1> $stdout 2> $stderr
    if ($LASTEXITCODE -ne 0) {
        throw "Full role build failed for shard $shard (exit $LASTEXITCODE)"
    }
}

"completed full shards 2-4 at $(Get-Date -Format o)" |
    Set-Content -LiteralPath (Join-Path $logdir "full_serial_status.txt") -Encoding utf8
