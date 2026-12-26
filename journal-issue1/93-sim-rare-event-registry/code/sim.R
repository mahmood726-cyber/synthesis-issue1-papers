# Study 93 known-truth simulation driver. Run from the study folder.
# Usage: Rscript code/sim.R <reps> <glmm_reps> <outdir> [workers]
# One CSV per cell (scenario x k x theta x tau) in <outdir>; finished cells are skipped, so the run is resumable.
suppressMessages({library(parallel); library(jsonlite)})
args <- commandArgs(TRUE); reps <- as.integer(args[1]); greps <- as.integer(args[2]); outdir <- args[3]
workers <- if (length(args) > 3) as.integer(args[4]) else 7
dir.create(outdir, showWarnings = FALSE, recursive = TRUE)
cal <- fromJSON("results/calibration.json")
sizes <- function(ev, spec) {
  t <- read.csv(sprintf("results/trials_%s.csv", ev)); t <- t[t$randomised == "True" & t$parallel == "True" & t$interv == "True" & t$cmp2 == "True", ]
  if (spec == "E") t <- t[pmin(t$n0, t$n1) >= 10, ]
  as.matrix(t[, c("n0", "n1")])
}
NN <- list(serious_D = sizes("serious", "D"), serious_E = sizes("serious", "E"), deaths_D = sizes("deaths", "D"))
SC <- list(
  REG_serious  = list(P = list(type = "ln", size = "registry", mu = cal$serious_D_M2$mu, sigma = cal$serious_D_M2$sigma, pi0 = cal$serious_D_M2$pi0), NN = "serious_D"),
  REG_deaths   = list(P = list(type = "ln", size = "registry", mu = cal$deaths_D_M2$mu, sigma = cal$deaths_D_M2$sigma, pi0 = cal$deaths_D_M2$pi0), NN = "deaths_D"),
  REG_serious_E = list(P = list(type = "ln", size = "registry", mu = cal$serious_E_M2$mu, sigma = cal$serious_E_M2$sigma, pi0 = cal$serious_E_M2$pi0), NN = "serious_E"),
  REG_M1_serious = list(P = list(type = "ln", size = "registry", mu = cal$serious_D_M1$mu, sigma = cal$serious_D_M1$sigma), NN = "serious_D"),
  CONV_p01 = list(P = list(type = "fixed", size = "uniform", p0 = 0.01), NN = "serious_D"),
  CONV_p03 = list(P = list(type = "fixed", size = "uniform", p0 = 0.03), NN = "serious_D"),
  CONV_p10 = list(P = list(type = "fixed", size = "uniform", p0 = 0.10), NN = "serious_D"),
  CONVREGSIZE_p03 = list(P = list(type = "fixed", size = "registry", p0 = 0.03), NN = "serious_D"),
  CTRL_common_p20 = list(P = list(type = "fixed", size = "uniform", p0 = 0.20), NN = "serious_D"))
grid <- expand.grid(k = c(3, 6, 10, 20), theta = c(0, 0.7), tau = c(0, 0.5), stringsAsFactors = FALSE)
jobs <- list(); j <- 0
for (sn in names(SC)) for (g in seq_len(nrow(grid))) { j <- j + 1; jobs[[j]] <- list(id = j, scen = sn, k = grid$k[g], theta = grid$theta[g], tau = grid$tau[g]) }
todo <- Filter(function(jb) !file.exists(file.path(outdir, sprintf("cell_%03d.csv", jb$id))), jobs)
cat(length(jobs), "cells,", length(todo), "to run\n")
cl <- makeCluster(workers)
clusterExport(cl, c("SC", "NN", "reps", "greps", "outdir"), envir = environment())
clusterEvalQ(cl, source("code/methods.R"))
runjob <- function(jb) {
  S <- SC[[jb$scen]]; set.seed(93000 + jb$id)
  doglmm <- jb$k <= 10; L <- vector("list", reps); dz <- 0; sz <- 0; ns <- 0
  for (r in seq_len(reps)) {
    d <- gen(jb$k, S$P, jb$theta, jb$tau, NN[[S$NN]])
    dz <- dz + sum(d$x1 + d$x0 == 0); sz <- sz + sum((d$x1 == 0) != (d$x0 == 0)); ns <- ns + jb$k
    L[[r]] <- fit_all(d, jb$theta, doglmm && r <= greps)
  }
  idx <- seq_len(reps)
  R <- rbind(summarise_reps(L, jb$theta, "all"), summarise_reps(L[idx %% 2 == 1], jb$theta, "A"), summarise_reps(L[idx %% 2 == 0], jb$theta, "B"))
  R$scen <- jb$scen; R$k <- jb$k; R$theta <- jb$theta; R$tau <- jb$tau; R$gen_double_zero <- dz / ns; R$gen_single_zero <- sz / ns
  write.csv(R, file.path(outdir, sprintf("cell_%03d.csv", jb$id)), row.names = FALSE); jb$id
}
res <- parLapplyLB(cl, todo, runjob)
stopCluster(cl); cat("done", length(res), "cells\n")
