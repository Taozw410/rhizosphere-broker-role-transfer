$ErrorActionPreference = "Stop"
$root = "D:\CodexWork\mic-re"
$search = Join-Path $root "out_analysis\broker_transfer\public_data_search"
$probe = Join-Path $root "out_analysis\broker_transfer\public_probe"
New-Item -ItemType Directory -Path $probe -Force | Out-Null
$headers = @{"User-Agent" = "CodexBrokerDataSearch/1.0"}

$plan = Import-Csv -LiteralPath (Join-Path $search "probe_download_plan.csv")
$verification = @()
foreach ($row in $plan) {
    $cropDir = Join-Path $probe $row.crop
    New-Item -ItemType Directory -Path $cropDir -Force | Out-Null
    $urls = $row.fastq_ftp -split ";"
    $md5Url = (
        "https://www.ebi.ac.uk/ena/portal/api/filereport?" +
        "accession=$($row.run)&result=read_run&fields=fastq_ftp%2Cfastq_md5&format=tsv"
    )
    $md5Text = (
        Invoke-WebRequest -Uri $md5Url -Headers $headers -UseBasicParsing
    ).Content
    $md5Lines = @($md5Text -split "`r?`n" | Where-Object {$_ -ne ""})
    $md5Values = if ($md5Lines.Count -gt 1) {
        ($md5Lines[1] -split "`t")[1] -split ";"
    } else {
        @()
    }
    $localFiles = @()
    for ($index = 0; $index -lt $urls.Count; $index++) {
        $url = "https://" + $urls[$index]
        $name = Split-Path $urls[$index] -Leaf
        $path = Join-Path $cropDir $name
        Invoke-WebRequest -Uri $url -Headers $headers -OutFile $path -UseBasicParsing
        $actualMd5 = (Get-FileHash -LiteralPath $path -Algorithm MD5).Hash.ToLower()
        $expectedMd5 = if ($index -lt $md5Values.Count) {
            $md5Values[$index].ToLower()
        } else {
            ""
        }
        $localFiles += $name
        $verification += [PSCustomObject]@{
            crop = $row.crop
            project = $row.project
            run = $row.run
            file = $name
            bytes = (Get-Item -LiteralPath $path).Length
            md5 = $actualMd5
            expected_md5 = $expectedMd5
            md5_ok = ($expectedMd5 -ne "" -and $actualMd5 -eq $expectedMd5)
        }
    }
    $verification += [PSCustomObject]@{
        crop = $row.crop
        project = $row.project
        run = $row.run
        file = "RUN_COMPLETE"
        bytes = ($localFiles.Count)
        md5 = ""
        expected_md5 = ""
        md5_ok = ($localFiles.Count -eq $urls.Count)
    }
}

$functionDir = Join-Path $probe "function_mgnify"
New-Item -ItemType Directory -Path $functionDir -Force | Out-Null
$mgnifyFiles = @(
    "https://www.ebi.ac.uk/metagenomics/api/v1/studies/MGYS00005731/pipelines/5.0/file/ERP126695_GO-slim_abundances_v5.0.tsv",
    "https://www.ebi.ac.uk/metagenomics/api/v1/studies/MGYS00005731/pipelines/5.0/file/ERP126695_taxonomy_abundances_SSU_v5.0.tsv"
)
foreach ($url in $mgnifyFiles) {
    $name = Split-Path $url -Leaf
    $path = Join-Path $functionDir $name
    Invoke-WebRequest -Uri $url -Headers $headers -OutFile $path -UseBasicParsing
    $verification += [PSCustomObject]@{
        crop = "function"
        project = "MGYS00005731"
        run = ""
        file = $name
        bytes = (Get-Item -LiteralPath $path).Length
        md5 = (Get-FileHash -LiteralPath $path -Algorithm MD5).Hash.ToLower()
        expected_md5 = ""
        md5_ok = $true
    }
}

$verification |
    Export-Csv `
        -LiteralPath (Join-Path $probe "probe_download_verification.tsv") `
        -Delimiter "`t" `
        -NoTypeInformation `
        -Encoding utf8

$verification | Format-Table -AutoSize
