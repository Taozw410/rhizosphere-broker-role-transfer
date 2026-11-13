$ErrorActionPreference = "Stop"

$renv = "D:\bioenv\envs\riz16s"
$rscript = Join-Path $renv "Lib\R\bin\Rscript.exe"
$script = "D:\CodexWork\mic-re\scripts\build_study_role_matrix.R"
$logdir = "D:\CodexWork\mic-re\out_analysis\broker_transfer\logs"
New-Item -ItemType Directory -Path $logdir -Force | Out-Null

$env:PATH = "$renv\Library\bin;$renv\Lib\R\bin;$env:PATH"
foreach ($prevalence in @("0.15", "0.40")) {
    $tag = $prevalence.Replace(".", "")
    $stdout = Join-Path $logdir ("prevalence_{0}.log" -f $tag)
    $stderr = Join-Path $logdir ("prevalence_{0}.err.log" -f $tag)
    & $rscript $script "1" "1" "fast" $prevalence 1> $stdout 2> $stderr
    if ($LASTEXITCODE -ne 0) {
        throw "Prevalence sensitivity failed at $prevalence"
    }
}

"completed prevalence sensitivity at $(Get-Date -Format o)" |
    Set-Content -LiteralPath (
        Join-Path $logdir "prevalence_serial_status.txt"
    ) -Encoding utf8
