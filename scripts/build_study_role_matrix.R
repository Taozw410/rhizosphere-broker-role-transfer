#!/usr/bin/env Rscript
# Build direct per-study taxon role matrices for the broker-transfer project.
#
# Primary network setting:
#   - total reads >= 5,000;
#   - genus-level features only;
#   - within-study prevalence >= 25%;
#   - rarefy each study to min(5,000, 10th percentile of genus reads);
#   - require >= 8 samples and >= 15 retained genera;
#   - SparCC, CLR-Spearman, SPIEC-EASI MB and GLASSO;
#   - dense estimators thresholded at the top 10% absolute off-diagonal values;
#   - role extraction in the largest connected component;
#   - 20 degree-preserving null graphs for betweenness/eigenvector z.
#
# Usage:
#   conda run -p D:\bioenv\envs\riz16s Rscript build_study_role_matrix.R

.libPaths(c("D:/CodexWork/mic-re/Rlib", .libPaths()))
suppressPackageStartupMessages({
  library(SpiecEasi)
  library(vegan)
  library(Matrix)
  library(igraph)
})

root <- "D:/CodexWork/mic-re"
outdir <- file.path(root, "out_analysis/broker_transfer")

args <- commandArgs(trailingOnly = TRUE)
shard <- if (length(args) >= 1L) as.integer(args[1]) else 1L
n_shards <- if (length(args) >= 2L) as.integer(args[2]) else 1L
mode <- if (length(args) >= 3L) args[3] else "full"
prevalence_threshold <- if (length(args) >= 4L) {
  as.numeric(args[4])
} else {
  0.25
}
if (
  is.na(shard) || is.na(n_shards) ||
  shard < 1L || shard > n_shards || n_shards < 1L
) {
  stop(
    "Usage: build_study_role_matrix.R ",
    "<shard> <n_shards> [fast|full] [prevalence]"
  )
}
if (!mode %in% c("fast", "full")) {
  stop("mode must be 'fast' or 'full'")
}
if (
  is.na(prevalence_threshold) ||
  prevalence_threshold <= 0 ||
  prevalence_threshold >= 1
) {
  stop("prevalence threshold must be between 0 and 1")
}
prevalence_tag <- sprintf(
  "prev%03d", round(prevalence_threshold * 100)
)
suffix <- if (n_shards == 1L) "all" else sprintf("shard%d", shard)
suffix <- paste0(mode, "_", prevalence_tag, "_", suffix)
estimator_names <- if (mode == "fast") {
  c("sparcc", "spearman_clr")
} else {
  c("sparcc", "spearman_clr", "mb_adj", "glasso_wi")
}
netdir <- file.path(outdir, "study_networks")
if (abs(prevalence_threshold - 0.25) > 1e-12) {
  netdir <- file.path(outdir, paste0("study_networks_", prevalence_tag))
}
dir.create(netdir, recursive = TRUE, showWarnings = FALSE)

min_total_reads <- 5000L
min_genus_reads <- 1000L
min_samples <- 8L
min_nodes <- 15L
min_lcc <- 10L
top_fraction <- 0.10
n_null <- 20L
seed0 <- 20261104L

say <- function(...) {
  cat(sprintf("[%s] ", format(Sys.time(), "%H:%M:%S")), ..., "\n")
  flush.console()
}

clr_transform <- function(mat, pseudocount = 1) {
  log_mat <- log(mat + pseudocount)
  log_mat - rowMeans(log_mat)
}

robust_z <- function(observed, null_matrix) {
  med <- apply(null_matrix, 1, median, na.rm = TRUE)
  mad_value <- apply(null_matrix, 1, mad, na.rm = TRUE)
  sd_value <- apply(null_matrix, 1, sd, na.rm = TRUE)
  scale_value <- ifelse(mad_value > 0, 1.4826 * mad_value, sd_value)
  z <- ifelse(scale_value > 0, (observed - med) / scale_value, 0)
  pmin(pmax(z, -10), 10)
}

extract_roles <- function(adjacency, nodes, metadata, seed) {
  diag(adjacency) <- FALSE
  if (!any(adjacency)) {
    return(NULL)
  }
  graph <- graph_from_adjacency_matrix(adjacency, mode = "max")
  component <- components(graph)
  lcc_id <- which.max(component$csize)
  lcc_nodes <- which(component$membership == lcc_id)
  n_lcc <- length(lcc_nodes)
  if (n_lcc < min_lcc) {
    return(NULL)
  }
  graph_lcc <- induced_subgraph(graph, lcc_nodes)
  observed_betweenness <- betweenness(
    graph_lcc, directed = FALSE, normalized = TRUE
  )
  observed_eigen <- tryCatch(
    abs(
      eigen(
        as.matrix(as_adjacency_matrix(graph_lcc, sparse = FALSE)),
        symmetric = TRUE
      )$vectors[, 1]
    ),
    error = function(e) rep(NA_real_, n_lcc)
  )
  observed_eigen <- observed_eigen / sum(observed_eigen, na.rm = TRUE)
  observed_degree <- as.numeric(degree(graph_lcc))

  null_betweenness <- matrix(
    NA_real_, nrow = n_lcc, ncol = n_null
  )
  null_eigen <- matrix(
    NA_real_, nrow = n_lcc, ncol = n_null
  )
  valid_null <- 0L
  set.seed(seed)
  for (null_index in seq_len(n_null)) {
    rewired <- NULL
    for (attempt in seq_len(5)) {
      candidate <- tryCatch(
        rewire(
          graph_lcc,
          with = keeping_degseq(
            loops = FALSE,
            niter = max(1000, 5 * ecount(graph_lcc))
          )
        ),
        error = function(e) NULL
      )
      if (!is.null(candidate) && is_connected(candidate)) {
        rewired <- candidate
        break
      }
    }
    if (is.null(rewired)) {
      next
    }
    valid_null <- valid_null + 1L
    null_betweenness[, valid_null] <- betweenness(
      rewired, directed = FALSE, normalized = TRUE
    )
    null_eigen_value <- tryCatch(
      abs(
        eigen(
          as.matrix(as_adjacency_matrix(rewired, sparse = FALSE)),
          symmetric = TRUE
        )$vectors[, 1]
      ),
      error = function(e) rep(NA_real_, n_lcc)
    )
    null_eigen[, valid_null] <- (
      null_eigen_value / sum(null_eigen_value, na.rm = TRUE)
    )
  }
  if (valid_null < 5L) {
    return(NULL)
  }
  null_betweenness <- null_betweenness[
    , seq_len(valid_null), drop = FALSE
  ]
  null_eigen <- null_eigen[
    , seq_len(valid_null), drop = FALSE
  ]
  betweenness_z <- robust_z(observed_betweenness, null_betweenness)
  eigen_z <- robust_z(observed_eigen, null_eigen)
  degree_sd <- sd(observed_degree)
  degree_z <- if (
    is.na(degree_sd) || degree_sd == 0
  ) {
    rep(0, length(observed_degree))
  } else {
    (observed_degree - mean(observed_degree)) / degree_sd
  }
  data.frame(
    project = metadata$project,
    cluster = metadata$cluster,
    crop = metadata$crop,
    n_samples = metadata$n_samples,
    rarefaction_depth = metadata$rarefaction_depth,
    n_nodes = length(nodes),
    estimator = metadata$estimator,
    feature = nodes[lcc_nodes],
    lcc_n = n_lcc,
    lcc_frac = n_lcc / length(nodes),
    n_null = valid_null,
    degree = observed_degree,
    degree_z = degree_z,
    betweenness = as.numeric(observed_betweenness),
    eigen = as.numeric(observed_eigen),
    btw_null_z = as.numeric(betweenness_z),
    eig_null_z = as.numeric(eigen_z),
    stringsAsFactors = FALSE
  )
}

feature_matrix <- read.csv(
  file.path(root, "out_analysis/feature_matrix.csv"),
  check.names = FALSE
)
genus_features <- grep("^g__", names(feature_matrix), value = TRUE)
feature_matrix <- feature_matrix[
  feature_matrix$all_reads >= min_total_reads,
]
platform <- read.csv(
  file.path(root, "out_analysis/platform_cluster.csv"),
  stringsAsFactors = FALSE
)
cluster_map <- setNames(
  platform$platform_cluster, platform$project
)

all_projects <- sort(unique(feature_matrix$project))
projects <- all_projects[
  (seq_along(all_projects) - 1L) %% n_shards == (shard - 1L)
]
say(
  "mode", mode, "| shard", shard, "/", n_shards,
  "| assigned projects:", length(projects),
  "| genus features:", length(genus_features),
  "| samples after total-read filter:", nrow(feature_matrix)
)

role_rows <- list()
manifest_rows <- list()

for (project_index in seq_along(projects)) {
  project <- projects[project_index]
  global_index <- match(project, all_projects)
  project_data <- feature_matrix[
    feature_matrix$project == project,
  ]
  crop <- project_data$crop[1]
  cluster <- unname(cluster_map[project])
  if (is.na(cluster) || !nzchar(cluster)) {
    cluster <- project
  }

  prevalence <- colMeans(project_data[, genus_features] > 0)
  retained <- genus_features[prevalence >= prevalence_threshold]
  if (length(retained) < min_nodes) {
    say(
      project, "SKIP: only", length(retained),
      "genera pass prevalence", prevalence_threshold
    )
    manifest_rows[[length(manifest_rows) + 1L]] <- data.frame(
      project = project,
      crop = crop,
      cluster = cluster,
      status = "skip",
      reason = "too_few_prevalent_genera",
      n_samples = nrow(project_data),
      n_nodes = length(retained),
      rarefaction_depth = NA_integer_,
      estimator = NA_character_,
      lcc_nodes = NA_integer_,
      nonmissing_roles = NA_integer_,
      network_errors = "",
      stringsAsFactors = FALSE
    )
    next
  }

  count_matrix <- as.matrix(project_data[, retained])
  row_totals <- rowSums(count_matrix)
  keep_samples <- row_totals >= min_genus_reads
  count_matrix <- count_matrix[keep_samples, , drop = FALSE]
  if (nrow(count_matrix) < min_samples) {
    say(
      project, "SKIP: only", nrow(count_matrix),
      "samples have >=", min_genus_reads, "genus reads"
    )
    manifest_rows[[length(manifest_rows) + 1L]] <- data.frame(
      project = project,
      crop = crop,
      cluster = cluster,
      status = "skip",
      reason = "too_few_samples_after_genus_depth",
      n_samples = nrow(count_matrix),
      n_nodes = length(retained),
      rarefaction_depth = NA_integer_,
      estimator = NA_character_,
      lcc_nodes = NA_integer_,
      nonmissing_roles = NA_integer_,
      network_errors = "",
      stringsAsFactors = FALSE
    )
    next
  }

  row_totals <- rowSums(count_matrix)
  depth <- max(
    min_genus_reads,
    min(5000L, as.integer(quantile(row_totals, 0.10, names = FALSE)))
  )
  count_matrix <- count_matrix[
    row_totals >= depth, , drop = FALSE
  ]
  if (nrow(count_matrix) < min_samples) {
    say(project, "SKIP after rarefaction-depth filter")
    manifest_rows[[length(manifest_rows) + 1L]] <- data.frame(
      project = project,
      crop = crop,
      cluster = cluster,
      status = "skip",
      reason = "too_few_samples_after_rarefaction_depth",
      n_samples = nrow(count_matrix),
      n_nodes = length(retained),
      rarefaction_depth = depth,
      estimator = NA_character_,
      lcc_nodes = NA_integer_,
      nonmissing_roles = NA_integer_,
      network_errors = "",
      stringsAsFactors = FALSE
    )
    next
  }
  set.seed(seed0 + global_index)
  rarefied <- as.matrix(rrarefy(count_matrix, depth))
  say(
    as.character(project_index), "/", length(projects), project,
    "| crop", crop, "| samples", nrow(rarefied),
    "| nodes", length(retained), "| depth", depth
  )

  network_path <- file.path(netdir, paste0(project, ".rds"))
  if (file.exists(network_path)) {
    saved_network <- readRDS(network_path)
    cached_complete <- all(
      estimator_names %in% names(saved_network$networks)
    )
  } else {
    saved_network <- NULL
    cached_complete <- FALSE
  }
  if (cached_complete) {
    networks <- saved_network$networks
    network_error <- saved_network$errors
    say(project, "| reused complete cached network")
  } else {
    networks <- list()
    network_error <- character()

    sparcc_result <- tryCatch(
      SpiecEasi::sparcc(rarefied),
      error = function(e) {
        network_error <<- c(
          network_error, paste("sparcc:", conditionMessage(e))
        )
        NULL
      }
    )
    if (!is.null(sparcc_result)) {
      networks$sparcc <- sparcc_result$Cor
    }

    spearman_clr <- tryCatch(
      cor(clr_transform(rarefied), method = "spearman"),
      error = function(e) {
        network_error <<- c(
          network_error, paste("spearman_clr:", conditionMessage(e))
        )
        NULL
      }
    )
    if (!is.null(spearman_clr)) {
      networks$spearman_clr <- spearman_clr
    }

    if (mode == "full") {
      pulsar_params <- list(
        rep.num = 10L,
        ncores = 1L,
        seed = seed0 + global_index
      )
      glasso_result <- tryCatch(
        SpiecEasi::spiec.easi(
          rarefied,
          method = "glasso",
          lambda.min.ratio = 0.2,
          nlambda = 10L,
          pulsar.params = pulsar_params
        ),
        error = function(e) {
          network_error <<- c(
            network_error, paste("glasso_wi:", conditionMessage(e))
          )
          NULL
        }
      )
      if (!is.null(glasso_result)) {
        networks$glasso_wi <- as.matrix(getRefit(glasso_result))
      }

      mb_result <- tryCatch(
        SpiecEasi::spiec.easi(
          rarefied,
          method = "mb",
          lambda.min.ratio = 0.2,
          nlambda = 10L,
          pulsar.params = pulsar_params
        ),
        error = function(e) {
          network_error <<- c(
            network_error, paste("mb_adj:", conditionMessage(e))
          )
          NULL
        }
      )
      if (!is.null(mb_result)) {
        networks$mb_adj <- as.matrix(getRefit(mb_result))
      }
    }

    saveRDS(
      list(
        project = project,
        crop = crop,
        cluster = cluster,
        nodes = retained,
        n_samples = nrow(rarefied),
        rarefaction_depth = depth,
        networks = networks,
        errors = network_error
      ),
      network_path
    )
  }

  for (estimator in intersect(estimator_names, names(networks))) {
    matrix_value <- as.matrix(networks[[estimator]])
    diag(matrix_value) <- NA_real_
    absolute_value <- abs(matrix_value)
    if (estimator %in% c("glasso_wi", "mb_adj")) {
      adjacency <- matrix_value != 0
      adjacency[is.na(adjacency)] <- FALSE
    } else {
      threshold <- quantile(
        absolute_value, 1 - top_fraction, na.rm = TRUE
      )
      adjacency <- absolute_value >= threshold
      adjacency[is.na(adjacency)] <- FALSE
    }
    diag(adjacency) <- FALSE
    role_table <- extract_roles(
      adjacency,
      retained,
      list(
        project = project,
        crop = crop,
        cluster = cluster,
        n_samples = nrow(rarefied),
        rarefaction_depth = depth,
        estimator = estimator
      ),
      seed = seed0 + global_index * 100L + match(
        estimator, c("sparcc", "spearman_clr", "mb_adj", "glasso_wi")
      )
    )
    if (is.null(role_table)) {
      manifest_rows[[length(manifest_rows) + 1L]] <- data.frame(
        project = project,
        crop = crop,
        cluster = cluster,
        status = "partial",
        reason = paste0(estimator, "_no_estimable_lcc"),
        n_samples = nrow(rarefied),
        n_nodes = length(retained),
        rarefaction_depth = depth,
        estimator = estimator,
        lcc_nodes = NA_integer_,
        nonmissing_roles = NA_integer_,
        network_errors = paste(network_error, collapse = " | "),
        stringsAsFactors = FALSE
      )
      next
    }
    role_rows[[length(role_rows) + 1L]] <- role_table
    manifest_rows[[length(manifest_rows) + 1L]] <- data.frame(
      project = project,
      crop = crop,
      cluster = cluster,
      status = "ok",
      reason = "",
      n_samples = nrow(rarefied),
      n_nodes = length(retained),
      rarefaction_depth = depth,
      estimator = estimator,
      lcc_nodes = role_table$lcc_n[1],
      nonmissing_roles = nrow(role_table),
      network_errors = paste(network_error, collapse = " | "),
      stringsAsFactors = FALSE
    )
  }
}

if (length(role_rows)) {
  roles <- do.call(rbind, role_rows)
  write.csv(
    roles,
    file.path(
      outdir,
      paste0("taxon_study_role_primary_long_", suffix, ".csv")
    ),
    row.names = FALSE,
    fileEncoding = "UTF-8"
  )
  say("role rows:", nrow(roles), "| studies:", length(unique(roles$project)))
}
if (length(manifest_rows)) {
  manifest <- do.call(rbind, manifest_rows)
  manifest_path <- file.path(
    outdir,
    paste0("taxon_study_role_primary_manifest_", suffix, ".csv")
  )
  write.csv(
    manifest, manifest_path, row.names = FALSE, fileEncoding = "UTF-8"
  )
  say("manifest:", manifest_path)
}
say("done")
