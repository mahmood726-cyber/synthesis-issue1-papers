# Second implementation of the two primary ratios: metafor::rma.mv for the REML fit, and the closed-form
# intercept-only CR2 variance and Satterthwaite degrees of freedom. Shares no code with analyse.py.
#   Rscript check.R data/pairs.json results/check.json
suppressMessages({library(metafor); library(jsonlite)})
a <- commandArgs(trailingOnly = TRUE)
p <- fromJSON(a[1])
p <- p[p$kind == "main", ]

fit <- function(d, yi, vi) {
  d$yi <- yi; d$vi <- vi
  m <- rma.mv(yi, vi, random = ~ 1 | sponsor/nct, data = d, method = "REML", sparse = TRUE)
  ts <- m$sigma2[1]; tt <- m$sigma2[2]
  inv <- 1 / (vi + tt)
  s <- tapply(inv, d$sponsor, sum)
  w <- s / (1 + ts * s)                           # 1' V_j^-1 1
  z <- tapply(inv * yi, d$sponsor, sum) / (1 + ts * s)  # 1' V_j^-1 y
  M <- 1 / sum(w); mu <- M * sum(z); h <- M * w
  se <- sqrt(M^2 * sum((z - w * mu)^2 / (1 - h)))
  q <- h^2 / (1 - h)
  df <- 1 / (sum(h^2) + sum(q)^2 - sum(q^2))
  list(trials = nrow(d), sponsors = length(s), ratio = exp(mu), low = exp(mu - qt(.975, df) * se),
       high = exp(mu + qt(.975, df) * se), df = df, tau2_sponsor = ts, tau2_trial = tt)
}

cv <- p[p$vtype == "final" & p$ratio_unit & p$mt > 0 & p$mp > 0, ]
ch <- p[p$vtype == "change", ]
corr <- function(d) 1 / (2 * (d$nt - 1)) - 1 / (2 * (d$np - 1))
dfv <- function(d) 1 / (2 * (d$nt - 1)) + 1 / (2 * (d$np - 1))
out <- list(
  "CV ratio, final values" = fit(cv, log((cv$st / cv$mt) / (cv$sp / cv$mp)) + corr(cv),
                                 cv$st^2 / (cv$nt * cv$mt^2) + cv$sp^2 / (cv$np * cv$mp^2) + dfv(cv)),
  "variability ratio, change from baseline" = fit(ch, log(ch$st / ch$sp) + corr(ch), dfv(ch)))
write_json(out, a[2], auto_unbox = TRUE, digits = 10, pretty = TRUE)
print(toJSON(out, auto_unbox = TRUE, digits = 6, pretty = TRUE))
