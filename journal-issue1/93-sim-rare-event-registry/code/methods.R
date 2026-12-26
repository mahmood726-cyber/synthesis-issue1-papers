# Study 93: data generators and estimators for rare-event pooling of log odds ratios (sourced by sim.R and validate_methods.R).
# Every estimator returns c(est, se, cover) or NA for all three. NA means "failed or undefined" and is counted as a failure.
suppressMessages(library(metafor))
expit <- function(x) 1 / (1 + exp(-x))
NACV <- c(est = NA_real_, se = NA_real_, cover = NA_real_)

# Generator. P: list(type = 'fixed' (p0) | 'ln' (mu, sigma, optional pi0), size = 'registry' | 'uniform').
# NNm: two-column matrix of registry arm sizes. Arm order is randomised (control arm not identified in the registry).
gen <- function(k, P, theta, tau, NNm) {
  if (P$size == "registry") {
    i <- sample.int(nrow(NNm), k, TRUE); nn <- NNm[i, , drop = FALSE]; sw <- runif(k) < 0.5
    n0 <- ifelse(sw, nn[, 1], nn[, 2]); n1 <- ifelse(sw, nn[, 2], nn[, 1])
  } else { n0 <- sample(30:300, k, TRUE); n1 <- n0 }
  p0 <- if (P$type == "fixed") rep(P$p0, k) else expit(rnorm(k, P$mu, P$sigma))
  th <- theta + tau * rnorm(k)
  p1 <- expit(qlogis(p0) + th)
  x0 <- rbinom(k, n0, p0); x1 <- rbinom(k, n1, p1)
  if (!is.null(P$pi0) && P$pi0 > 0) { sz <- runif(k) < P$pi0; x0[sz] <- 0; x1[sz] <- 0 }
  data.frame(x1 = x1, n1 = n1, x0 = x0, n0 = n0)
}

wald <- function(est, se, truth, df = NULL) {
  q <- if (is.null(df)) qnorm(0.975) else qt(0.975, df)
  c(est = est, se = se, cover = as.numeric(abs(est - truth) < q * se))
}
safe <- function(f) {
  r <- tryCatch(suppressWarnings(f()), error = function(e) NULL)
  if (is.null(r) || length(r) < 3 || any(!is.finite(r[1:3]))) NACV else r
}

# Hand-coded fixed-effect exact conditional likelihood (noncentral hypergeometric) for the common log OR.
# Studies with a double-zero or a full-event margin carry no information and drop out. Newton-Raphson; the MLE is infinite when
# every informative study sits at an extreme of its support; that case (|theta| > 15 or no convergence) is returned as NA.
cmel_prep <- function(d) {
  m <- d$x1 + d$x0; lo <- pmax(0, m - d$n0); hi <- pmin(d$n1, m); inf <- hi > lo
  if (!any(inf)) return(NULL)
  x1 <- d$x1[inf]; n1 <- d$n1[inf]; n0 <- d$n0[inf]; m <- m[inf]; lo <- lo[inf]; hi <- hi[inf]
  list(x1 = x1, lo = lo, lw = lapply(seq_along(x1), function(i) { j <- lo[i]:hi[i]; list(j = j, lw = lchoose(n1[i], j) + lchoose(n0[i], m[i] - j)) }))
}
cmel_mom <- function(pr, th) {
  s <- 0; v <- 0; ll <- 0
  for (i in seq_along(pr$lw)) {
    a <- pr$lw[[i]]$lw + th * pr$lw[[i]]$j; a0 <- max(a); w <- exp(a - a0); Z <- sum(w); p <- w / Z
    e <- sum(p * pr$lw[[i]]$j); s <- s + (pr$x1[i] - e); v <- v + (sum(p * pr$lw[[i]]$j^2) - e^2)
    ll <- ll + th * pr$x1[i] + pr$lw[[i]]$lw[pr$x1[i] - pr$lo[i] + 1] - (a0 + log(Z))
  }
  c(U = s, I = v, ll = ll)
}
cmel_fe_fit <- function(d) {
  pr <- cmel_prep(d); if (is.null(pr)) return(NULL)
  th <- 0
  for (it in 1:100) {
    mm <- cmel_mom(pr, th); if (!is.finite(mm["I"]) || mm["I"] <= 1e-12) return(NULL)
    step <- mm["U"] / mm["I"]; step <- max(min(step, 2), -2); th <- th + step
    if (abs(th) > 15) return(NULL)
    if (abs(step) < 1e-10) { mm <- cmel_mom(pr, th); return(c(est = unname(th), se = unname(1 / sqrt(mm["I"])), ll = unname(mm["ll"]))) }
  }
  NULL
}

# HKSJ on top of metafor REML: df = k_eff - 1 with k_eff the number of studies left after double-zero removal.
# df = 0 (one usable study) is a FAILURE (NA), not a NaN coverage.
hksj_fit <- function(d, truth) {
  m <- rma(ai = x1, n1i = n1, ci = x0, n2i = n0, data = d, measure = "OR", method = "REML", knha = TRUE, drop00 = TRUE, add = 0.5, to = "only0")
  if (m$k < 2) return(NACV)
  wald(as.numeric(m$beta), m$se, truth, df = m$k - 1)
}

# Methods. glmm = TRUE adds the binomial-normal mixed model (slow).
fit_all <- function(d, truth, glmm) {
  out <- list()
  out$peto <- safe(function() { m <- rma.peto(ai = x1, n1i = n1, ci = x0, n2i = n0, data = d); wald(as.numeric(m$beta), m$se, truth) })
  out$mh <- safe(function() { m <- rma.mh(ai = x1, n1i = n1, ci = x0, n2i = n0, data = d, measure = "OR"); wald(as.numeric(m$beta), m$se, truth) })
  out$iv05_DL <- safe(function() { m <- rma(ai = x1, n1i = n1, ci = x0, n2i = n0, data = d, measure = "OR", method = "DL", drop00 = TRUE, add = 0.5, to = "only0"); wald(as.numeric(m$beta), m$se, truth) })
  out$iv05_REMLhk <- safe(function() hksj_fit(d, truth))
  out$iv05_FE_all <- safe(function() { m <- rma(ai = x1, n1i = n1, ci = x0, n2i = n0, data = d, measure = "OR", method = "FE", drop00 = FALSE, add = 0.5, to = "all"); wald(as.numeric(m$beta), m$se, truth) })
  out$cmel_fe <- safe(function() { f <- cmel_fe_fit(d); if (is.null(f)) NACV else wald(f[["est"]], f[["se"]], truth) })
  if (glmm) out$glmm_UMRS <- safe(function() { m <- rma.glmm(ai = x1, n1i = n1, ci = x0, n2i = n0, data = d, measure = "OR", model = "UM.RS", method = "ML"); wald(as.numeric(m$beta), m$se, truth) })
  out
}
METHODS <- c("peto", "mh", "iv05_DL", "iv05_REMLhk", "iv05_FE_all", "cmel_fe", "glmm_UMRS")

# Summaries of a list of per-replicate result lists; one row per method.
summarise_reps <- function(L, theta, half) {
  do.call(rbind, lapply(METHODS, function(mth) {
    X <- Filter(Negate(is.null), lapply(L, function(x) x[[mth]]))
    if (length(X) == 0) return(NULL)
    M <- do.call(rbind, X); ok <- !is.na(M[, "est"]); e <- M[ok, "est"] - theta
    data.frame(method = mth, half = half, reps = nrow(M), n_ok = sum(ok),
               bias = if (sum(ok) > 0) mean(e) else NA, emp_sd = if (sum(ok) > 1) sd(e) else NA,
               rmse = if (sum(ok) > 0) sqrt(mean(e^2)) else NA,
               cover = if (sum(ok) > 0) mean(M[ok, "cover"]) else NA, mean_se = if (sum(ok) > 0) mean(M[ok, "se"]) else NA)
  }))
}
