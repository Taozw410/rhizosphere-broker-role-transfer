$ErrorActionPreference = "Stop"
$outdir = "D:\CodexWork\mic-re\out_analysis\broker_transfer\public_data_search"
New-Item -ItemType Directory -Path $outdir -Force | Out-Null

$headers = @{
    "User-Agent" = "CodexBrokerDataSearch/1.0"
}

# Route C, NCBI SRA keyword search.
$sraTerm = '((rhizosphere[All Fields] OR "root microbiome"[All Fields]) AND ("16S"[All Fields] OR amplicon[All Fields]) AND (maize[All Fields] OR corn[All Fields] OR rice[All Fields] OR wheat[All Fields]))'
$sraUrl = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=sra&retmode=json&retmax=100&sort=pub+date&term=" + [uri]::EscapeDataString($sraTerm)
Invoke-RestMethod -Uri $sraUrl -Headers $headers |
    ConvertTo-Json -Depth 10 |
    Set-Content -LiteralPath (Join-Path $outdir "ncbi_sra_search.json") -Encoding utf8

# Route C, ENA study-title keyword search.
$enaUrl = "https://www.ebi.ac.uk/ena/portal/api/search?result=study&query=study_title%3D%22%2Arhizosphere%2A%22&fields=study_accession%2Csecondary_study_accession%2Cstudy_title%2Ccenter_name%2Cfirst_public&format=tsv&limit=100"
Invoke-WebRequest -Uri $enaUrl -Headers $headers -UseBasicParsing |
    Select-Object -ExpandProperty Content |
    Set-Content -LiteralPath (Join-Path $outdir "ena_rhizosphere_studies.tsv") -Encoding utf8

# Route D, MGnify full-text study search.
$mgnifyUrl = "https://www.ebi.ac.uk/metagenomics/api/v1/studies?search=rhizosphere&page_size=100"
Invoke-RestMethod -Uri $mgnifyUrl -Headers $headers |
    ConvertTo-Json -Depth 20 |
    Set-Content -LiteralPath (Join-Path $outdir "mgnify_rhizosphere_studies.json") -Encoding utf8

# Route E, MGnify biome descriptors expose cross-biome study collections.
foreach ($biome in @(
    "root:Environmental:Terrestrial:Soil",
    "root:Host-associated:Plants:Rhizosphere",
    "root:Host-associated:Human:Digestive%20system",
    "root:Environmental:Aquatic:Marine"
)) {
    $safe = ($biome -replace "[:,%]", "_")
    $url = "https://www.ebi.ac.uk/metagenomics/api/v1/biomes/$biome/studies?page_size=50"
    try {
        Invoke-RestMethod -Uri $url -Headers $headers |
            ConvertTo-Json -Depth 20 |
            Set-Content -LiteralPath (Join-Path $outdir ("mgnify_biome_$safe.json")) -Encoding utf8
    } catch {
        $_ | Out-String |
            Set-Content -LiteralPath (Join-Path $outdir ("mgnify_biome_$safe.error.txt")) -Encoding utf8
    }
}

# Route E, Qiita study list endpoint.
try {
    Invoke-RestMethod -Uri "https://qiita.ucsd.edu/api/v2/study/search?query=soil" -Headers $headers |
        ConvertTo-Json -Depth 20 |
        Set-Content -LiteralPath (Join-Path $outdir "qiita_soil_studies.json") -Encoding utf8
} catch {
    $_ | Out-String |
        Set-Content -LiteralPath (Join-Path $outdir "qiita_soil_studies.error.txt") -Encoding utf8
}

Get-ChildItem -LiteralPath $outdir -File |
    Select-Object Name, Length |
    Sort-Object Name |
    Format-Table -AutoSize
