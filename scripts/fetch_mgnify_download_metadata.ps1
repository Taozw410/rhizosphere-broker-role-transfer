$ErrorActionPreference = "Stop"
$outdir = "D:\CodexWork\mic-re\out_analysis\broker_transfer\public_data_search"
New-Item -ItemType Directory -Path $outdir -Force | Out-Null

$studies = @(
    "MGYS00005179",
    "MGYS00005169",
    "MGYS00000967",
    "MGYS00003734",
    "MGYS00005731",
    "MGYS00006231",
    "MGYS00006229",
    "MGYS00006860"
)

$records = @()
foreach ($study in $studies) {
    foreach ($kind in @("downloads", "analyses")) {
        $url = "https://www.ebi.ac.uk/metagenomics/api/v1/studies/$study/$kind"
        try {
            $response = Invoke-RestMethod `
                -Uri $url `
                -Headers @{"User-Agent" = "CodexBrokerDataSearch/1.0"}
            $response |
                ConvertTo-Json -Depth 20 |
                Set-Content `
                    -LiteralPath (Join-Path $outdir ("mgnify_" + $study + "_" + $kind + ".json")) `
                    -Encoding utf8
            $data = @($response.data)
            foreach ($item in $data) {
                $attributes = $item.attributes
                $records += [PSCustomObject]@{
                    study = $study
                    kind = $kind
                    id = $item.id
                    description = $attributes.description.description
                    format = $attributes.'file-format'.name
                    compression = $attributes.'file-format'.compression
                    size = ""
                    analysis_status = $attributes.'group-type'
                }
            }
        } catch {
            $records += [PSCustomObject]@{
                study = $study
                kind = $kind
                id = ""
                description = "ERROR"
                format = $_.Exception.Message
                compression = ""
                size = ""
                analysis_status = ""
            }
        }
    }
}

$records |
    Export-Csv `
        -LiteralPath (Join-Path $outdir "mgnify_candidate_downloads.tsv") `
        -Delimiter "`t" `
        -NoTypeInformation `
        -Encoding utf8

$records | Format-Table -AutoSize
