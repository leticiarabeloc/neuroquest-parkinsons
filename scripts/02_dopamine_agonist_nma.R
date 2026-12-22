# NeuroQuest 2026: Focused Network Meta-Analysis (NMA)
# Comparative Efficacy of Dopamine Agonists in Parkinson's Disease
# Dataset: NeuroDataSets::parkinsons_dopamine_list (7 studies, 5 treatments, 15 arms)

suppressPackageStartupMessages({
  library(NeuroDataSets)
  library(metafor)
  library(dplyr)
  library(jsonlite)
})

dir.create("data", showWarnings = FALSE, recursive = TRUE)

data(parkinsons_dopamine_list)
arms <- tibble::tibble(
  Study   = as.integer(parkinsons_dopamine_list$Study),
  Treat   = as.character(parkinsons_dopamine_list$Treat),
  Outcome = as.numeric(parkinsons_dopamine_list$Outcomes),
  SE      = as.numeric(parkinsons_dopamine_list$SE),
  Var     = SE^2
)

treats <- c("Placebo", "Pramipexole", "Ropinirole", "Bromocriptine", "Cabergoline")
arms$Treat <- factor(arms$Treat, levels = treats)

# ==============================================================================
# 1. BUILD STUDY-LEVEL CONTRASTS & EXACT MULTI-ARM COVARIANCE MATRIX (V)
# ==============================================================================
# For each study, choose the lowest-order treatment as the study baseline arm:
#   Study 1: ref = Placebo       -> Ropinirole - Placebo
#   Study 2: ref = Placebo       -> Pramipexole - Placebo
#   Study 3: ref = Placebo       -> Pramipexole - Placebo, Bromocriptine - Placebo (cov = Var(Placebo))
#   Study 4: ref = Ropinirole    -> Bromocriptine - Ropinirole
#   Study 5: ref = Ropinirole    -> Bromocriptine - Ropinirole
#   Study 6: ref = Bromocriptine -> Cabergoline - Bromocriptine
#   Study 7: ref = Bromocriptine -> Cabergoline - Bromocriptine

contrast_rows <- list()
V_blocks <- list()
row_idx <- 1

for (s in sort(unique(arms$Study))) {
  sub <- arms |> filter(Study == s) |> arrange(Treat)
  ref <- sub[1, ]
  nonref <- sub[-1, ]
  k <- nrow(nonref)

  V_s <- matrix(ref$Var, nrow = k, ncol = k)
  diag(V_s) <- nonref$Var + ref$Var
  V_blocks[[length(V_blocks) + 1]] <- V_s

  for (j in seq_len(k)) {
    nr <- nonref[j, ]
    design_vec <- setNames(rep(0, length(treats) - 1), treats[-1])
    if (as.character(nr$Treat) != "Placebo")  design_vec[as.character(nr$Treat)]  <-  1
    if (as.character(ref$Treat) != "Placebo") design_vec[as.character(ref$Treat)] <- -1

    contrast_rows[[row_idx]] <- tibble::tibble(
      contrast_id = row_idx,
      Study       = s,
      ref_treat   = as.character(ref$Treat),
      cmp_treat   = as.character(nr$Treat),
      yi          = nr$Outcome - ref$Outcome,
      vi          = nr$Var + ref$Var,
      se          = sqrt(nr$Var + ref$Var),
      ci_low      = (nr$Outcome - ref$Outcome) - 1.96 * sqrt(nr$Var + ref$Var),
      ci_high     = (nr$Outcome - ref$Outcome) + 1.96 * sqrt(nr$Var + ref$Var),
      Pramipexole   = design_vec["Pramipexole"],
      Ropinirole    = design_vec["Ropinirole"],
      Bromocriptine = design_vec["Bromocriptine"],
      Cabergoline   = design_vec["Cabergoline"]
    )
    row_idx <- row_idx + 1
  }
}

contrasts <- bind_rows(contrast_rows)
V <- as.matrix(Matrix::bdiag(V_blocks))

cat("=== STUDY-LEVEL CONTRASTS (8 contrasts from 7 studies) ===\n")
print(contrasts |> select(Study, cmp_treat, ref_treat, yi, se, ci_low, ci_high))

# ==============================================================================
# 2. FIT FIXED-EFFECT AND RANDOM-EFFECTS NETWORK META-ANALYSIS (metafor::rma.mv)
# ==============================================================================
X <- as.matrix(contrasts |> select(Pramipexole, Ropinirole, Bromocriptine, Cabergoline))

# Fixed-effect NMA
res_fe <- rma.mv(
  yi = contrasts$yi,
  V  = V,
  mods = ~ X - 1,
  method = "FE"
)

# Random-effects NMA (common heterogeneity variance tau^2, multi-arm corr = 0.5)
res_re_std <- rma.mv(
  yi = yi,
  V  = V,
  mods = ~ Pramipexole + Ropinirole + Bromocriptine + Cabergoline - 1,
  random = ~ factor(contrast_id) | Study,
  struct = "CS",
  rho = 0.5,
  data = contrasts,
  method = "REML"
)

cat("\n=== FIXED-EFFECT NMA vs PLACEBO ===\n")
print(coef(summary(res_fe)))
cat(sprintf("Q_total = %.3f, df = %d, p = %.4f\n", res_fe$QE, res_fe$k - res_fe$p, res_fe$QEp))

cat("\n=== RANDOM-EFFECTS NMA vs PLACEBO (tau^2 shared, multi-arm rho = 0.5) ===\n")
print(coef(summary(res_re_std)))
cat(sprintf("tau^2 = %.4f, tau = %.4f\n", res_re_std$tau2, sqrt(res_re_std$tau2)))

# I^2 from Q_total and df
df_q <- res_fe$k - res_fe$p
I2 <- max(0, (res_fe$QE - df_q) / res_fe$QE) * 100
cat(sprintf("I^2 (global residual heterogeneity/inconsistency) = %.1f%%\n", I2))

# ==============================================================================
# 3. PAIRWISE LEAGUE TABLE (5 x 5) — ROW MINUS COLUMN (negative favors ROW)
# ==============================================================================
make_league <- function(mod) {
  b <- c(Placebo = 0, setNames(as.numeric(coef(mod)), treats[-1]))
  S <- matrix(0, nrow = 5, ncol = 5, dimnames = list(treats, treats))
  S[2:5, 2:5] <- vcov(mod)

  out <- list()
  for (r in treats) {
    for (c in treats) {
      if (r == c) {
        out[[paste0(r, "|", c)]] <- list(diff = 0, se = 0, low = 0, high = 0, p = 1)
      } else {
        d  <- b[r] - b[c]
        se <- sqrt(S[r, r] + S[c, c] - 2 * S[r, c])
        z  <- d / se
        p  <- 2 * pnorm(-abs(z))
        out[[paste0(r, "|", c)]] <- list(
          diff = round(d, 3),
          se   = round(se, 3),
          low  = round(d - 1.96 * se, 3),
          high = round(d + 1.96 * se, 3),
          p    = signif(p, 3)
        )
      }
    }
  }
  out
}

# ==============================================================================
# 4. P-SCORES (Rücker & Schwarzer 2015) — FREQUENTIST ANALOGUE OF SUCRA
# ==============================================================================
compute_pscores <- function(mod) {
  b <- c(Placebo = 0, setNames(as.numeric(coef(mod)), treats[-1]))
  S <- matrix(0, nrow = 5, ncol = 5, dimnames = list(treats, treats))
  S[2:5, 2:5] <- vcov(mod)

  # Lower (more negative) outcome = BETTER
  ps <- sapply(treats, function(i) {
    others <- setdiff(treats, i)
    probs <- sapply(others, function(j) {
      d  <- b[i] - b[j]
      se <- sqrt(S[i, i] + S[j, j] - 2 * S[i, j])
      pnorm(-d / se)  # P(true effect_i < true effect_j)
    })
    mean(probs)
  })
  round(ps * 100, 1)
}

ps_fe <- compute_pscores(res_fe)
ps_re <- compute_pscores(res_re_std)
cat("\n=== P-SCORES (0-100%, higher = better) ===\n")
print(tibble::tibble(Treatment = treats, Pscore_FE = ps_fe, Pscore_RE = ps_re) |> arrange(desc(Pscore_FE)))

# ==============================================================================
# 5. MONTE CARLO RANK PROBABILITIES (SUCRA & P(best)) FROM POSTERIOR NORMAL
# ==============================================================================
set.seed(42)
compute_rank_probs <- function(mod, nsim = 20000) {
  mu <- as.numeric(coef(mod))
  Sigma <- vcov(mod)
  draws_nonref <- MASS::mvrnorm(nsim, mu = mu, Sigma = Sigma)
  draws <- cbind(Placebo = 0, draws_nonref)
  colnames(draws) <- treats

  # Rank 1 = lowest (most negative / best) outcome
  ranks <- t(apply(draws, 1, rank))
  rank_mat <- sapply(1:5, function(r) colMeans(ranks == r))
  colnames(rank_mat) <- paste0("Rank", 1:5)
  sucra <- sapply(1:5, function(j) {
    mean((5 - ranks[, j]) / 4) * 100
  })
  list(rank_mat = round(rank_mat * 100, 1), sucra = round(sucra, 1))
}

rp_fe <- compute_rank_probs(res_fe)
rp_re <- compute_rank_probs(res_re_std)
cat("\n=== RANK PROBABILITIES (FE, %) ===\n")
print(rp_fe$rank_mat)

# ==============================================================================
# 6. CONSISTENCY CHECK: DIRECT VS INDIRECT EVIDENCE (NODE-SPLITTING)
# ==============================================================================
# Using fixed-effect direct vs indirect estimates on the closed loop edges:
# Direct edges in the network:
#   Ropinirole vs Placebo      (Study 1)
#   Pramipexole vs Placebo     (Studies 2, 3)
#   Bromocriptine vs Placebo   (Study 3)
#   Bromocriptine vs Ropinirole (Studies 4, 5)
#   Cabergoline vs Bromocriptine (Studies 6, 7 - no indirect path, bridge edge)

direct_vs_indirect <- function(cmp, ref, drop_idx = NULL) {
  # Direct: inverse-variance pooled from contrasts directly comparing cmp vs ref
  # Check Study-level arm differences directly from `arms`
  direct_rows <- list()
  for (s in sort(unique(arms$Study))) {
    sub <- arms |> filter(Study == s, Treat %in% c(cmp, ref))
    if (nrow(sub) == 2) {
      a_cmp <- sub |> filter(Treat == cmp)
      a_ref <- sub |> filter(Treat == ref)
      direct_rows[[length(direct_rows) + 1]] <- tibble::tibble(
        yi = a_cmp$Outcome - a_ref$Outcome,
        vi = a_cmp$Var + a_ref$Var
      )
    }
  }
  ddf <- bind_rows(direct_rows)
  w <- 1 / ddf$vi
  d_est <- sum(w * ddf$yi) / sum(w)
  d_se  <- sqrt(1 / sum(w))

  # Network (FE) estimate
  b_fe <- c(Placebo = 0, setNames(as.numeric(coef(res_fe)), treats[-1]))
  S_fe <- matrix(0, nrow = 5, ncol = 5, dimnames = list(treats, treats))
  S_fe[2:5, 2:5] <- vcov(res_fe)
  n_est <- b_fe[cmp] - b_fe[ref]
  n_se  <- sqrt(S_fe[cmp, cmp] + S_fe[ref, ref] - 2 * S_fe[cmp, ref])

  # Indirect by back-calculation (Dias et al., 2010):
  # 1/v_ind = 1/v_net - 1/v_dir
  prec_net <- 1 / n_se^2
  prec_dir <- 1 / d_se^2
  prec_ind <- prec_net - prec_dir

  if (prec_ind <= 1e-6) {
    return(tibble::tibble(
      Comparison = paste0(cmp, " vs ", ref),
      k_direct = nrow(ddf),
      Direct = round(d_est, 3), Direct_SE = round(d_se, 3),
      Indirect = NA_real_, Indirect_SE = NA_real_,
      Network = round(n_est, 3), Network_SE = round(n_se, 3),
      Diff_Dir_Ind = NA_real_, z_incons = NA_real_, p_incons = NA_real_
    ))
  }

  i_se  <- sqrt(1 / prec_ind)
  i_est <- (n_est * prec_net - d_est * prec_dir) / prec_ind
  diff_di <- d_est - i_est
  se_diff <- sqrt(d_se^2 + i_se^2)
  z <- diff_di / se_diff
  p <- 2 * pnorm(-abs(z))

  tibble::tibble(
    Comparison = paste0(cmp, " vs ", ref),
    k_direct = nrow(ddf),
    Direct = round(d_est, 3), Direct_SE = round(d_se, 3),
    Indirect = round(i_est, 3), Indirect_SE = round(i_se, 3),
    Network = round(n_est, 3), Network_SE = round(n_se, 3),
    Diff_Dir_Ind = round(diff_di, 3),
    z_incons = round(z, 3),
    p_incons = round(p, 4)
  )
}

consistency_tbl <- bind_rows(
  direct_vs_indirect("Ropinirole", "Placebo"),
  direct_vs_indirect("Pramipexole", "Placebo"),
  direct_vs_indirect("Bromocriptine", "Placebo"),
  direct_vs_indirect("Bromocriptine", "Ropinirole"),
  direct_vs_indirect("Cabergoline", "Bromocriptine")
)

cat("\n=== CONSISTENCY CHECK (DIRECT vs INDIRECT, FE BACK-CALCULATION) ===\n")
print(consistency_tbl)

# Save CSV summaries
write.csv(contrasts |> select(Study, cmp_treat, ref_treat, yi, se, ci_low, ci_high),
          "data/nma_study_contrasts.csv", row.names = FALSE)
write.csv(consistency_tbl, "data/nma_consistency_check.csv", row.names = FALSE)

# Build JSON payload for dashboard verification
nma_summary <- list(
  fe_vs_placebo = tibble::tibble(
    Treatment = treats[-1],
    Est  = round(as.numeric(coef(res_fe)), 3),
    SE   = round(as.numeric(res_fe$se), 3),
    Low  = round(as.numeric(res_fe$ci.lb), 3),
    High = round(as.numeric(res_fe$ci.ub), 3),
    p    = signif(as.numeric(res_fe$pval), 3),
    Pscore = as.numeric(ps_fe[treats[-1]])
  ),
  re_vs_placebo = tibble::tibble(
    Treatment = treats[-1],
    Est  = round(as.numeric(coef(res_re_std)), 3),
    SE   = round(as.numeric(res_re_std$se), 3),
    Low  = round(as.numeric(res_re_std$ci.lb), 3),
    High = round(as.numeric(res_re_std$ci.ub), 3),
    p    = signif(as.numeric(res_re_std$pval), 3),
    Pscore = as.numeric(ps_re[treats[-1]])
  ),
  fit = list(
    Q_total = round(res_fe$QE, 3),
    df = df_q,
    Q_p = round(res_fe$QEp, 4),
    I2 = round(I2, 1),
    tau2 = round(res_re_std$tau2, 4),
    tau = round(sqrt(res_re_std$tau2), 4)
  ),
  league_fe = make_league(res_fe),
  league_re = make_league(res_re_std),
  rank_probs_fe = as.data.frame(rp_fe$rank_mat),
  rank_probs_re = as.data.frame(rp_re$rank_mat),
  consistency = consistency_tbl,
  arms = arms |> mutate(Treat = as.character(Treat))
)

write_json(nma_summary, "data/nma_results.json", pretty = TRUE, auto_unbox = TRUE)
cat("\nSaved data/nma_results.json successfully!\n")
