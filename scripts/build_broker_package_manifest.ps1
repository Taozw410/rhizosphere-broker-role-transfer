$ErrorActionPreference = "Stop"

$repoRoot = "D:\CodexWork\mic-re"
$packageRoot = Join-Path $repoRoot "论文6-broker预测"
$manifest = Join-Path $packageRoot "文件清单_SHA256.csv"
$files = @(
    Get-ChildItem -LiteralPath $packageRoot -File -Recurse -Force |
        Where-Object {$_.FullName -ne $manifest} |
        Sort-Object FullName
)

$rows = @()
foreach ($file in $files) {
    $relative = [IO.Path]::GetRelativePath($packageRoot, $file.FullName)
    $parts = $relative.Split([IO.Path]::DirectorySeparatorChar)
    $top = $parts[0]
    $source = ""
    $category = $top

    if ($relative -in @("README.md", "数据状态与复现说明.md")) {
        $source = "本目录生成"
        $category = "汇总说明"
    } elseif ($top -eq "图件") {
        $source = "本目录生成"
        $category = "论文图件"
    } elseif ($top -eq "投稿包_通用基础_20261113") {
        $source = "本目录生成"
        $category = "通用投稿基础包"
    } elseif ($top -eq "EM投稿包") {
        $source = "本目录生成"
        $category = "EM投稿包"
    } elseif ($top -eq "分析输出") {
        if ($file.Name -in @(
            "manuscript_draft.md",
            "manuscript_number_sources.md",
            "manuscript_audit.md",
            "statistical_reporting_audit.md",
            "figure_captions.md",
            "20261113_判断链_路线C论文整合.md"
        )) {
            $source = "本目录生成"
            $category = "稿件与审计快照"
        } elseif ($relative.StartsWith("分析输出\研究设计与GNN试点\", [StringComparison]::OrdinalIgnoreCase)) {
            $source = Join-Path (Join-Path $repoRoot "out_analysis") $file.Name
            $category = "研究设计与GNN试点"
        } elseif ($relative -eq "分析输出\logs\broker_transfer_build.log") {
            $source = Join-Path (Join-Path $repoRoot "out_analysis") "broker_transfer_build.log"
        } else {
            $sub = $relative.Substring("分析输出\".Length)
            $source = Join-Path (Join-Path $repoRoot "out_analysis\broker_transfer") $sub
        }
    } elseif ($top -eq "稿件") {
        $source = "本目录生成"
    } elseif ($top -eq "脚本") {
        if ($file.Name -eq "p4_network_benchmark.py") {
            $source = Join-Path $repoRoot "论文4-多研究仿真\scripts\p4_network_benchmark.py"
        } else {
            $source = Join-Path (Join-Path $repoRoot "scripts") $file.Name
        }
    } elseif ($top -eq "输入快照") {
        $source = switch ($file.Name) {
            "45_project_covariates.csv" {Join-Path $repoRoot "论文3-core_hub\数据\45_project_covariates.csv"}
            "45_project_design_covariates.csv" {Join-Path $repoRoot "论文3-core_hub\数据\45_project_design_covariates.csv"}
            "stable_broker_taxa.csv" {Join-Path $repoRoot "论文3-core_hub\分析输出\stable_broker_taxa.csv"}
            "feature_matrix.csv" {Join-Path $repoRoot "out_analysis\feature_matrix.csv"}
            "platform_cluster.csv" {Join-Path $repoRoot "out_analysis\platform_cluster.csv"}
            "study_covariates.csv" {Join-Path $repoRoot "out_analysis\study_covariates.csv"}
            "final45_selection.csv" {Join-Path $repoRoot "meta\final45_selection.csv"}
            "tree_edges.csv" {Join-Path $repoRoot "论文1-45项目分析\分析输出\tree_edges.csv"}
            default {""}
        }
    } elseif ($top -eq "路线C外部队列") {
        $routeSource = Join-Path $repoRoot "out_analysis\route_c_external"
        $sub = if ($parts.Count -gt 1) {
            ($parts | Select-Object -Skip 1) -join [IO.Path]::DirectorySeparatorChar
        } else {
            ""
        }
        if ($parts.Count -gt 1 -and $parts[1] -eq "脚本") {
            $source = Join-Path (Join-Path $repoRoot "scripts") $file.Name
            $category = "路线C脚本"
        } elseif ($parts.Count -gt 1 -and $parts[1] -eq "04_raw_data_index") {
            $source = Join-Path (Join-Path $routeSource "04_raw_fastq") $file.Name
            $category = "路线C原始数据审计"
        } elseif ($parts.Count -gt 1 -and $parts[1] -eq "运行日志") {
            $source = Join-Path $routeSource $file.Name
            $category = "路线C日志"
        } else {
            $source = Join-Path $routeSource $sub
        }
    } elseif ($top -eq "路线D功能层") {
        $routeSource = Join-Path $repoRoot "out_analysis\route_d_function"
        $sub = if ($parts.Count -gt 1) {
            ($parts | Select-Object -Skip 1) -join [IO.Path]::DirectorySeparatorChar
        } else {
            ""
        }
        if ($parts.Count -gt 1 -and $parts[1] -eq "脚本") {
            $source = Join-Path (Join-Path $repoRoot "scripts") $file.Name
            $category = "路线D脚本"
        } else {
            $source = Join-Path $routeSource $sub
            $category = "路线D功能层"
        }
    } elseif ($top -eq "路线E跨群系") {
        $routeSource = Join-Path $repoRoot "out_analysis\route_e_cross_biome"
        $sub = if ($parts.Count -gt 1) {
            ($parts | Select-Object -Skip 1) -join [IO.Path]::DirectorySeparatorChar
        } else {
            ""
        }
        if ($parts.Count -gt 1 -and $parts[1] -eq "脚本") {
            $source = Join-Path (Join-Path $repoRoot "scripts") $file.Name
            $category = "路线E脚本"
        } else {
            $source = Join-Path $routeSource $sub
            $category = "路线E跨群系"
        }
    }

    $partial = if ($file.Name.EndsWith(".partial", [StringComparison]::OrdinalIgnoreCase)) {
        "是"
    } else {
        "否"
    }
    $note = if ($partial -eq "是") {
        "部分下载；不可作为完整文件使用"
    } elseif ($file.Name -eq "ERR15978718_1.fastq.gz") {
        "完整下载；MD5 与 ENA 一致"
    } elseif ($file.Name -like "*taxonomy_abundances_SSU*.tsv" -or
              $file.Name -like "*GO-slim_abundances*.tsv") {
        "MGnify 分析表完整下载"
    } elseif ($file.Name -eq "manuscript_draft.md") {
        "含 2 个 CITATION 占位符和 1 处 AUTHOR_INPUT_NEEDED"
    } else {
        "快照"
    }

    $rows += [PSCustomObject]@{
        "相对路径" = $relative
        "字节数" = $file.Length
        "SHA256" = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash
        "原文件来源" = $source
        "文件类别" = $category
        "是否部分下载" = $partial
        "备注" = $note
    }
}
$rows | Export-Csv -LiteralPath $manifest -NoTypeInformation -Encoding utf8
[PSCustomObject]@{
    Files = $rows.Count
    MissingSourceMappings = @($rows | Where-Object {
        $_.原文件来源 -eq "" -or $_.原文件来源 -eq "来源未映射"
    }).Count
    Bytes = ($rows | Measure-Object 字节数 -Sum).Sum
} | Format-List
