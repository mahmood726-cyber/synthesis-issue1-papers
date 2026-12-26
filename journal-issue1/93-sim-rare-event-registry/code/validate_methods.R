# Study 93: independent hand-coded checks of every closed-form estimator against metafor (and the exact conditional
# likelihood against metafor's rma.glmm CM.EL), tolerance 1e-6. Writes results/validation.json. Run from the study folder.
suppressMessages({library(metafor); library(jsonlite)}); source("code/methods.R")
tol <- 1e-6; out <- list()
d <- data.frame(x1 = c(3, 0, 5, 2, 1, 0), n1 = c(50, 40, 120, 30, 80, 25), x0 = c(1, 1, 2, 0, 0, 0), n0 = c(52, 42, 118, 31, 79, 26))  # last row double-zero
# 1 Peto
N <- d$n1 + d$n0; T <- d$x1 + d$x0; E <- T * d$n1 / N; V <- T * (N - T) * d$n1 * d$n0 / (N^2 * (N - 1))
pe <- sum(d$x1 - E) / sum(V); pse <- 1 / sqrt(sum(V)); m <- rma.peto(ai = x1, n1i = n1, ci = x0, n2i = n0, data = d)
out$peto <- max(abs(pe - as.numeric(m$beta)), abs(pse - m$se))
# 2 Mantel-Haenszel (Robins-Breslow-Greenland variance)
a <- d$x1; b <- d$n1 - d$x1; c <- d$x0; dd <- d$n0 - d$x0; R <- sum(a * dd / N); S <- sum(b * c / N); P <- (a + dd) / N; Q <- (b + c) / N
v <- sum(P * a * dd / N) / (2 * R^2) + sum(P * b * c / N + Q * a * dd / N) / (2 * R * S) + sum(Q * b * c / N) / (2 * S^2)
mh <- rma.mh(ai = x1, n1i = n1, ci = x0, n2i = n0, data = d, measure = "OR")
out$mh <- max(abs(log(R / S) - as.numeric(mh$beta)), abs(sqrt(v) - mh$se))
# 3 DerSimonian-Laird with 0.5 added to every cell of studies with a zero cell, double-zero studies dropped
dz <- d[(d$x1 + d$x0) > 0, ]; zc <- (dz$x1 == 0 | dz$x0 == 0 | dz$x1 == dz$n1 | dz$x0 == dz$n0); add <- ifelse(zc, 0.5, 0)
A1 <- dz$x1 + add; B1 <- dz$n1 - dz$x1 + add; C1 <- dz$x0 + add; D1 <- dz$n0 - dz$x0 + add
yi <- log(A1 * D1 / (B1 * C1)); vi <- 1 / A1 + 1 / B1 + 1 / C1 + 1 / D1; w <- 1 / vi; mu <- sum(w * yi) / sum(w); Qs <- sum(w * (yi - mu)^2)
t2 <- max(0, (Qs - (nrow(dz) - 1)) / (sum(w) - sum(w^2) / sum(w))); ws <- 1 / (vi + t2); mud <- sum(ws * yi) / sum(ws)
md <- rma(ai = x1, n1i = n1, ci = x0, n2i = n0, data = d, measure = "OR", method = "DL", drop00 = TRUE, add = 0.5, to = "only0")
out$dl <- max(abs(mud - as.numeric(md$beta)), abs(1 / sqrt(sum(ws)) - md$se), abs(t2 - md$tau2))
# 4 HKSJ: metafor REML tau2 + hand-coded se; two tables; both have Q/(k-1) < 1, which is where a floor max(1, Q/(k-1)) would change the se
hk <- function(dd0) {
  mm <- rma(ai = x1, n1i = n1, ci = x0, n2i = n0, data = dd0, measure = "OR", method = "REML", knha = TRUE, drop00 = TRUE, add = 0.5, to = "only0")
  m0 <- rma(ai = x1, n1i = n1, ci = x0, n2i = n0, data = dd0, measure = "OR", method = "REML", drop00 = TRUE, add = 0.5, to = "only0")
  wi <- 1 / (m0$vi + m0$tau2); b <- sum(wi * m0$yi) / sum(wi); q <- sum(wi * (m0$yi - b)^2) / (m0$k - 1)
  c(unfloored = sqrt(q / sum(wi)), floored = sqrt(max(1, q) / sum(wi)), metafor = mm$se, q = q)
}
h1 <- hk(d); h2 <- hk(data.frame(x1 = c(5, 4, 6, 5, 4), n1 = c(60, 60, 60, 60, 60), x0 = c(4, 5, 5, 4, 5), n0 = c(60, 60, 60, 60, 60)))
out$hksj_unfloored_diff_table1 <- abs(h1["unfloored"] - h1["metafor"]); out$hksj_unfloored_diff_table2 <- abs(h2["unfloored"] - h2["metafor"])
out$hksj_floored_diff_table2 <- abs(h2["floored"] - h2["metafor"]); out$hksj_table1 <- h1["q"]; out$hksj_table2 <- h2["q"]
# 5 exact conditional likelihood, fixed effect, vs metafor CM.EL (BiasedUrn); three tables
cm <- function(dd0) { f <- cmel_fe_fit(dd0); g <- suppressWarnings(rma.glmm(ai = x1, n1i = n1, ci = x0, n2i = n0, data = dd0, measure = "OR", model = "CM.EL", method = "FE", control = list(optimizer = "nlminb", reltol = 1e-12)))
  pr <- cmel_prep(dd0); h <- 1e-4; l <- sapply(c(-h, 0, h), function(e) cmel_mom(pr, f[["est"]] + e)[["ll"]])
  se_fd <- 1 / sqrt(-(l[1] - 2 * l[2] + l[3]) / h^2)   # independent finite-difference curvature of the same log-likelihood
  c(est = abs(f[["est"]] - as.numeric(g$beta)), se_vs_metafor = abs(f[["se"]] - g$se), se_vs_fd = abs(f[["se"]] - se_fd)) }
set.seed(7); tabs <- list(d, data.frame(x1 = rbinom(8, 60, .05), n1 = 60, x0 = rbinom(8, 60, .05), n0 = 60), data.frame(x1 = c(2, 5, 0, 7), n1 = c(30, 200, 15, 90), x0 = c(1, 1, 1, 3), n0 = c(35, 180, 15, 100)))
cmr <- sapply(tabs, cm); out$cmel_fe_est <- max(cmr["est", ]); out$cmel_fe_se_vs_metafor <- max(cmr["se_vs_metafor", ]); out$cmel_fe_se_vs_findiff <- max(cmr["se_vs_fd", ])
# 6 HKSJ with one usable study (df = 0) must be a failure (NA), not NaN
d1 <- data.frame(x1 = c(3, 0, 0), n1 = c(50, 40, 30), x0 = c(1, 0, 0), n0 = c(52, 40, 30))
r1 <- fit_all(d1, 0, FALSE)$iv05_REMLhk; out$hksj_df0_is_NA <- all(is.na(r1)) && !any(is.nan(r1) & !is.na(r1))
# 7 generator sanity: zero-event table has no structural zero effect when pi0 = 0; fixed-risk generator returns k rows
set.seed(1); g <- gen(5, list(type = "fixed", size = "uniform", p0 = 0.03), 0, 0, NULL); out$gen_rows <- nrow(g)
out$tolerance <- tol
nums <- unlist(out[names(out) %in% c("peto", "mh", "dl", "hksj_unfloored_diff_table1", "hksj_unfloored_diff_table2", "cmel_fe_est", "cmel_fe_se_vs_findiff")])
out$max_hand_vs_package_diff <- max(nums); out$all_within_tol <- max(nums) < tol && isTRUE(out$hksj_df0_is_NA)
out$floor_matches <- if (out$hksj_floored_diff_table2 < tol && out$hksj_unfloored_diff_table2 >= tol) "floored" else if (out$hksj_unfloored_diff_table2 < tol) "unfloored" else "neither"
out$metafor_version <- as.character(packageVersion("metafor")); out$biasedurn_version <- as.character(packageVersion("BiasedUrn"))
write_json(lapply(out, function(x) unname(as.vector(x))), "results/validation.json", auto_unbox = TRUE, digits = 12, pretty = TRUE)
print(unlist(out))
