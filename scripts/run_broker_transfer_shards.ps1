$ErrorActionPreference = "Stop"

$renv = "D:\bioenv\envs\riz16s"
$rscript = Join-Path $renv "Lib\R\bin\Rscript.exe"
$script = "D:\CodexWork\mic-re\scripts\build_study_role_matrix.R"
$logdir = "D:\CodexWork\mic-re\out_analysis\broker_transfer\logs"
New-Item -ItemType Directory -Path $logdir -Force | Out-Null

$processes = @()
foreach ($shard in 1..4) {
    $stdout = Join-Path $logdir ("shard{0}.log" -f $shard)
    $stderr = Join-Path $logdir ("shard{0}.err.log" -f $shard)
    $process = Start-Process `
        -FilePath $rscript `
        -ArgumentList @($script, "$shard", "4") `
        -RedirectStandardOutput $stdout `
        -RedirectStandardError $stderr `
        -Environment @{
            PATH = "$renv\Library\bin;$renv\Lib\R\bin;$env:PATH"
        } `
        -WindowStyle Hidden `
        -PassThru
    $processes += [PSCustomObject]@{
        shard = $shard
        pid = $process.Id
        stdout = $stdout
        stderr = $stderr
    }
}

$processes | Format-Table -AutoSize
