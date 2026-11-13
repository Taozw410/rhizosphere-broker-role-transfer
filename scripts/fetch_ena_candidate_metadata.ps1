$ErrorActionPreference = "Stop"
$outdir = "D:\CodexWork\mic-re\out_analysis\broker_transfer\public_data_search"
New-Item -ItemType Directory -Path $outdir -Force | Out-Null

$candidates = @(
    "PRJEB104640", "PRJNA1005591", "PRJNA1015669", "PRJNA1092665",
    "PRJNA1022580", "PRJNA1062967", "PRJEB77048", "PRJNA1105040",
    "PRJDB13616", "PRJDB19884", "PRJDB35524", "PRJNA1089842",
    "PRJNA1044052", "PRJEB54664",
    "PRJEB98904", "PRJNA1095845", "PRJNA1082480", "PRJEB76879",
    "PRJNA1109326", "PRJNA1052028"
)

$allRows = @()
$summary = @()
foreach ($accession in $candidates) {
    $url = "https://www.ebi.ac.uk/ena/portal/api/filereport?accession=$accession&result=read_run&fields=run_accession%2Csample_accession%2Cfastq_ftp%2Cfastq_bytes%2Cread_count%2Cbase_count%2Clibrary_strategy%2Clibrary_source%2Clibrary_selection%2Cinstrument_model&format=tsv"
    try {
        $content = (
            Invoke-WebRequest `
                -Uri $url `
                -UseBasicParsing `
                -Headers @{"User-Agent" = "CodexBrokerDataSearch/1.0"}
        ).Content
        $path = Join-Path $outdir ("ena_runs_" + $accession + ".tsv")
        $content | Set-Content -LiteralPath $path -Encoding utf8
        $lines = @($content -split "`r?`n" | Where-Object { $_ -ne "" })
        if ($lines.Count -gt 1) {
            $header = $lines[0] -split "`t"
            for ($i = 1; $i -lt $lines.Count; $i++) {
                $fields = $lines[$i] -split "`t"
                $record = [ordered]@{project = $accession}
                for ($j = 0; $j -lt $header.Count; $j++) {
                    $record[$header[$j]] = if ($j -lt $fields.Count) { $fields[$j] } else { "" }
                }
                $allRows += [PSCustomObject]$record
            }
            $projectRows = @($allRows | Where-Object {$_.project -eq $accession})
            $summary += [PSCustomObject]@{
                project = $accession
                runs = $projectRows.Count
                samples = ($projectRows.sample_accession | Sort-Object -Unique).Count
                fastq_rows = @($projectRows | Where-Object {$_.fastq_ftp -ne ""}).Count
                strategies = (($projectRows.library_strategy | Sort-Object -Unique) -join ";")
                sources = (($projectRows.library_source | Sort-Object -Unique) -join ";")
                selections = (($projectRows.library_selection | Sort-Object -Unique) -join ";")
                instruments = (($projectRows.instrument_model | Sort-Object -Unique) -join ";")
                total_reads = (($projectRows | Measure-Object -Property read_count -Sum).Sum)
                total_bases = (($projectRows | Measure-Object -Property base_count -Sum).Sum)
            }
        }
    } catch {
        $summary += [PSCustomObject]@{
            project = $accession
            runs = 0
            samples = 0
            fastq_rows = 0
            strategies = "ERROR"
            sources = $_.Exception.Message
            selections = ""
            instruments = ""
            total_reads = 0
            total_bases = 0
        }
    }
}

$allRows | Export-Csv -LiteralPath (Join-Path $outdir "ena_candidate_runs.tsv") -Delimiter "`t" -NoTypeInformation -Encoding utf8
$summary | Export-Csv -LiteralPath (Join-Path $outdir "ena_candidate_project_summary.tsv") -Delimiter "`t" -NoTypeInformation -Encoding utf8
$summary | Format-Table -AutoSize
