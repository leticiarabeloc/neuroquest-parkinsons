# NeuroQuest 2026: Parkinson's Disease (ICD-10 G20)
# Reproducible Brazil DATASUS/TabNet SIA/SUS Analysis
# Exact Procedure x Region x Year Matrix (2015 residual vs. 2016-2025 strict),
# Cost-Reporting Audit (processing window 2016-2025), and Macro-Regional Access
# vs. SIH/SUS In-Hospital CFR (strictly 2016-2025)
#
# Sources (none contain cyproterone 0604120010):
#   - sia_cnv_qabr22121545_229_1_115.PDF: 0604030010 Bromocriptine 2.5 mg (Year x Region)
#   - sia_cnv_qabr22241845_229_1_115.PDF: 0604030045 Pramipexole 0.125 mg (Year x Region)
#   - sia_cnv_qabr22552245_229_1_115.PDF: 0604030053 Pramipexole 0.25 mg (Year x Region)
#   - sia_cnv_qabr00035945_229_1_115.PDF: 0604030061 Pramipexole 1 mg (Year x Region)
#   - sia_cnv_qabr21474145_229_1_115.PDF: SIA/SUS Valor apresentado (processing window 2016-2025)
#   - SIH/SUS ICD-10 G20 CSVs from 01_tabnet_rwe_analysis.R

suppressPackageStartupMessages({
  library(dplyr)
  library(tidyr)
  library(ggplot2)
  library(scales)
})

dir.create("data", showWarnings = FALSE, recursive = TRUE)
dir.create("figures", showWarnings = FALSE, recursive = TRUE)

# ==============================================================================
# 1. EXACT PROCEDURE x REGION x YEAR MATRIX (2015-2025) FROM 4 TABNET PDFs
# ==============================================================================
siasus_wide <- tibble::tribble(
  ~SIGTAP_Code, ~Procedure,             ~Drug,           ~Strength_mg, ~Year, ~North,  ~Northeast, ~Southeast, ~South,  ~`Central-West`,
  # 0604030010 — Bromocriptine 2.5 mg (sia_cnv_qabr22121545_229_1_115.PDF)
  "0604030010", "Bromocriptine 2.5 mg", "Bromocriptine", 2.500,        2015,       0,          0,        308,       0,              28,
  "0604030010", "Bromocriptine 2.5 mg", "Bromocriptine", 2.500,        2016,      60,      10001,     141375,   11136,           10391,
  "0604030010", "Bromocriptine 2.5 mg", "Bromocriptine", 2.500,        2017,       0,       3216,     107799,   26120,            8485,
  "0604030010", "Bromocriptine 2.5 mg", "Bromocriptine", 2.500,        2018,       0,       1336,     102597,   24552,           10220,
  "0604030010", "Bromocriptine 2.5 mg", "Bromocriptine", 2.500,        2019,       0,        436,      24729,   10168,            5798,
  "0604030010", "Bromocriptine 2.5 mg", "Bromocriptine", 2.500,        2020,       0,       1702,      22874,    5508,             694,
  "0604030010", "Bromocriptine 2.5 mg", "Bromocriptine", 2.500,        2021,       0,        972,      13909,    4532,               0,
  "0604030010", "Bromocriptine 2.5 mg", "Bromocriptine", 2.500,        2022,       0,         84,        602,       0,               0,
  "0604030010", "Bromocriptine 2.5 mg", "Bromocriptine", 2.500,        2023,       0,          0,          0,       0,               0,
  "0604030010", "Bromocriptine 2.5 mg", "Bromocriptine", 2.500,        2024,       0,          0,          0,       0,               0,
  "0604030010", "Bromocriptine 2.5 mg", "Bromocriptine", 2.500,        2025,       0,          0,          0,       0,               0,
  # 0604030045 — Pramipexole 0.125 mg (sia_cnv_qabr22241845_229_1_115.PDF)
  "0604030045", "Pramipexole 0.125 mg", "Pramipexole",   0.125,        2015,       0,       7290,        180,      90,             480,
  "0604030045", "Pramipexole 0.125 mg", "Pramipexole",   0.125,        2016,   41430,     142471,    1360750,  294463,           60681,
  "0604030045", "Pramipexole 0.125 mg", "Pramipexole",   0.125,        2017,   34130,     147135,    1401482,  302644,           64312,
  "0604030045", "Pramipexole 0.125 mg", "Pramipexole",   0.125,        2018,   33770,     129052,    1412053,  290120,           59945,
  "0604030045", "Pramipexole 0.125 mg", "Pramipexole",   0.125,        2019,   23650,     143420,    1444346,  308440,           65570,
  "0604030045", "Pramipexole 0.125 mg", "Pramipexole",   0.125,        2020,   22850,     141614,    1481281,  339625,           83405,
  "0604030045", "Pramipexole 0.125 mg", "Pramipexole",   0.125,        2021,   24320,     148683,    1551901,  372375,           99736,
  "0604030045", "Pramipexole 0.125 mg", "Pramipexole",   0.125,        2022,   45438,     186345,    1616141,  462187,           93772,
  "0604030045", "Pramipexole 0.125 mg", "Pramipexole",   0.125,        2023,   55876,     211985,    1704083,  516132,          107005,
  "0604030045", "Pramipexole 0.125 mg", "Pramipexole",   0.125,        2024,   84240,     277239,    1779389,  704442,          145501,
  "0604030045", "Pramipexole 0.125 mg", "Pramipexole",   0.125,        2025,   85000,     296858,    1870329,  865773,          157663,
  # 0604030053 — Pramipexole 0.25 mg (sia_cnv_qabr22552245_229_1_115.PDF)
  "0604030053", "Pramipexole 0.25 mg",  "Pramipexole",   0.250,        2015,       0,      44755,       4575,     330,            1860,
  "0604030053", "Pramipexole 0.25 mg",  "Pramipexole",   0.250,        2016,  262193,    1970575,   10022863, 2975852,          632654,
  "0604030053", "Pramipexole 0.25 mg",  "Pramipexole",   0.250,        2017,  278277,    2394592,   10072493, 3225849,          641293,
  "0604030053", "Pramipexole 0.25 mg",  "Pramipexole",   0.250,        2018,  339291,    2365843,    9259033, 3323065,          653670,
  "0604030053", "Pramipexole 0.25 mg",  "Pramipexole",   0.250,        2019,  243745,    2275890,    7131634, 3202579,          690973,
  "0604030053", "Pramipexole 0.25 mg",  "Pramipexole",   0.250,        2020,  271524,    2364025,    8581808, 3458394,          723450,
  "0604030053", "Pramipexole 0.25 mg",  "Pramipexole",   0.250,        2021,  260660,    2241892,    7420652, 3301562,          653357,
  "0604030053", "Pramipexole 0.25 mg",  "Pramipexole",   0.250,        2022,  345552,    2571455,    8829459, 3689964,          820939,
  "0604030053", "Pramipexole 0.25 mg",  "Pramipexole",   0.250,        2023,  370349,    2601784,    8824820, 4246485,          917022,
  "0604030053", "Pramipexole 0.25 mg",  "Pramipexole",   0.250,        2024,  498485,    2948083,    8970524, 4676784,         1062192,
  "0604030053", "Pramipexole 0.25 mg",  "Pramipexole",   0.250,        2025,  408535,    2935909,    9055359, 5026266,         1152916,
  # 0604030061 — Pramipexole 1 mg (sia_cnv_qabr00035945_229_1_115.PDF)
  "0604030061", "Pramipexole 1 mg",     "Pramipexole",   1.000,        2015,       0,      43562,       5402,      90,            1669,
  "0604030061", "Pramipexole 1 mg",     "Pramipexole",   1.000,        2016,  382565,    1829026,    7882353, 3286663,          933799,
  "0604030061", "Pramipexole 1 mg",     "Pramipexole",   1.000,        2017,  360197,    2120807,    7940260, 3714402,          981428,
  "0604030061", "Pramipexole 1 mg",     "Pramipexole",   1.000,        2018,  350411,    2040882,    7546415, 3776412,         1016487,
  "0604030061", "Pramipexole 1 mg",     "Pramipexole",   1.000,        2019,  295434,    2113613,    5780965, 3730309,         1086482,
  "0604030061", "Pramipexole 1 mg",     "Pramipexole",   1.000,        2020,  270230,    2022273,    7089730, 3832419,         1067000,
  "0604030061", "Pramipexole 1 mg",     "Pramipexole",   1.000,        2021,  290819,    2235032,    5979984, 3480178,          985308,
  "0604030061", "Pramipexole 1 mg",     "Pramipexole",   1.000,        2022,  346614,    2226280,    7133236, 4136136,         1072645,
  "0604030061", "Pramipexole 1 mg",     "Pramipexole",   1.000,        2023,  354707,    2185408,    6824229, 4281581,         1102406,
  "0604030061", "Pramipexole 1 mg",     "Pramipexole",   1.000,        2024,  456960,    2519892,    6852911, 4347989,         1117624,
  "0604030061", "Pramipexole 1 mg",     "Pramipexole",   1.000,        2025,  456547,    2495106,    6887108, 4514349,         1135085
)

# Assert cyproterone (0604120010) is absent
stopifnot(!("0604120010" %in% siasus_wide$SIGTAP_Code))
stopifnot(identical(sort(unique(siasus_wide$SIGTAP_Code)),
                    c("0604030010", "0604030045", "0604030053", "0604030061")))

region_levels <- c("North", "Northeast", "Southeast", "South", "Central-West")

siasus_proc_region_year <- siasus_wide |>
  pivot_longer(
    cols = all_of(region_levels),
    names_to = "Region",
    values_to = "Tablets"
  ) |>
  mutate(
    Year = as.integer(Year),
    Region = factor(Region, levels = region_levels),
    Active_mg = Tablets * Strength_mg,
    Period_Flag = ifelse(Year == 2015L, "Residual_2015", "Matched_2016_2025")
  ) |>
  arrange(SIGTAP_Code, Year, Region)

write.csv(siasus_proc_region_year, "data/tabnet_siasus_proc_region_year_2015_2025.csv", row.names = FALSE)

# Derive annual wide table programmatically (replaces hardcoded siasus_annual)
siasus_annual <- siasus_proc_region_year |>
  group_by(SIGTAP_Code, Procedure, Drug, Strength_mg, Year) |>
  summarise(Tablets = sum(Tablets), .groups = "drop") |>
  pivot_wider(names_from = Year, values_from = Tablets) |>
  arrange(SIGTAP_Code)

write.csv(siasus_annual, "data/tabnet_siasus_annual_2015_2025.csv", row.names = FALSE)

# Derive Table 2 summary (strictly 2016-2025)
siasus_2016_2025 <- siasus_proc_region_year |>
  filter(Year >= 2016L) |>
  group_by(SIGTAP_Code, Procedure, Drug, Strength_mg) |>
  summarise(
    Tablets_2016_2025 = sum(Tablets),
    Vol_2016          = sum(Tablets[Year == 2016L]),
    Vol_2025          = sum(Tablets[Year == 2025L]),
    Change_pct        = ifelse(Vol_2016 > 0, 100 * (Vol_2025 - Vol_2016) / Vol_2016, NA_real_),
    .groups = "drop"
  ) |>
  mutate(
    Share_pct = 100 * Tablets_2016_2025 / sum(Tablets_2016_2025),
    Presented_Value_BRL = ifelse(SIGTAP_Code == "0604030010", 885971.07, NA_real_),
    Cost_Window_Note = ifelse(
      SIGTAP_Code == "0604030010",
      "Processing window 2016-2025 (may include 336 residual 2015 tablets)",
      "Unreported in TabNet SIA/SUS (administrative gap)"
    )
  ) |>
  arrange(SIGTAP_Code)

write.csv(siasus_2016_2025, "data/tabnet_siasus_annual_summary_2016_2025.csv", row.names = FALSE)

# ==============================================================================
# 2. READ SIH/SUS (STRICTLY 2016-2025) FROM 01_tabnet_rwe_analysis.R OUTPUTS
# ==============================================================================
region_map <- c(
  "Norte"        = "North",
  "Nordeste"     = "Northeast",
  "Sudeste"      = "Southeast",
  "Sul"          = "South",
  "Centro-Oeste" = "Central-West"
)

sih_hosp_raw <- read.csv("data/tabnet_g20_hosp_region_year.csv", check.names = FALSE)
sih_deaths_raw <- read.csv("data/tabnet_g20_deaths_region_year.csv", check.names = FALSE)

sih_hosp_2016_2025 <- sih_hosp_raw |>
  pivot_longer(-Region, names_to = "Year", values_to = "Hospitalizations") |>
  mutate(Year = as.integer(Year), Region = unname(region_map[Region])) |>
  filter(Year >= 2016L) |>
  group_by(Region) |>
  summarise(SIH_Hosp_2016_2025 = sum(Hospitalizations), .groups = "drop")

sih_deaths_2015 <- sih_deaths_raw |>
  pivot_longer(-Region, names_to = "Year", values_to = "Deaths") |>
  mutate(Year = as.integer(Year), Region = unname(region_map[Region])) |>
  filter(Year == 2015L) |>
  summarise(Total = sum(Deaths)) |>
  pull(Total)

sih_deaths_2016_2025 <- sih_deaths_raw |>
  pivot_longer(-Region, names_to = "Year", values_to = "Deaths") |>
  mutate(Year = as.integer(Year), Region = unname(region_map[Region])) |>
  filter(Year >= 2016L) |>
  group_by(Region) |>
  summarise(SIH_Deaths_2016_2025 = sum(Deaths), .groups = "drop")

# Monetary values from sia_cnv_qabr21474145_229_1_115.PDF (processing window 2016-2025)
bromo_brl_df <- tibble::tribble(
  ~Region,        ~Bromocriptine_BRL, ~Pramipexole_BRL, ~BRL_Window_Note,
  "North",                    82.80,          NA_real_, "Processing window 2016-2025 (may include 336 residual 2015 tablets)",
  "Northeast",             26982.36,          NA_real_, "Processing window 2016-2025 (may include 336 residual 2015 tablets)",
  "Southeast",            662177.39,          NA_real_, "Processing window 2016-2025 (may include 336 residual 2015 tablets)",
  "South",                138348.20,          NA_real_, "Processing window 2016-2025 (may include 336 residual 2015 tablets)",
  "Central-West",          58380.32,          NA_real_, "Processing window 2016-2025 (may include 336 residual 2015 tablets)"
)

# Helper function to aggregate regional SIA/SUS table for a given year filter
build_regional_table <- function(df_long) {
  df_long |>
    group_by(Region) |>
    summarise(
      Pramipexole_Tab       = sum(Tablets[Drug == "Pramipexole"]),
      Bromocriptine_Tab     = sum(Tablets[Drug == "Bromocriptine"]),
      Total_Tab             = sum(Tablets),
      Pram_Active_mg        = sum(Active_mg[Drug == "Pramipexole"]),
      .groups = "drop"
    ) |>
    mutate(Region = as.character(Region)) |>
    left_join(bromo_brl_df, by = "Region") |>
    left_join(sih_hosp_2016_2025, by = "Region") |>
    left_join(sih_deaths_2016_2025, by = "Region") |>
    mutate(
      Region            = factor(Region, levels = region_levels),
      Pram_Share_pct    = 100 * Pramipexole_Tab / Total_Tab,
      Bromo_Share_pct   = 100 * Bromocriptine_Tab / Total_Tab,
      Tab_Share_Brazil  = 100 * Total_Tab / sum(Total_Tab),
      Hosp_Share_Brazil = 100 * SIH_Hosp_2016_2025 / sum(SIH_Hosp_2016_2025),
      Tablets_per_Hosp  = Total_Tab / SIH_Hosp_2016_2025,
      Pram_mg_per_Hosp  = Pram_Active_mg / SIH_Hosp_2016_2025,
      CFR_pct           = 100 * SIH_Deaths_2016_2025 / SIH_Hosp_2016_2025
    ) |>
    arrange(Region)
}

# STRICT 2016-2025 Table 3 (no hardcoded values)
regional_equity_cost <- build_regional_table(siasus_proc_region_year |> filter(Year >= 2016L))
# CONSOLIDATED 2015-2025 (for Before vs. After comparison only)
regional_cons_2015_2025 <- build_regional_table(siasus_proc_region_year)

# Export strict 2016-2025 CSV (rounded display values alongside exact mass)
regional_export <- regional_equity_cost |>
  mutate(
    Pram_Share_pct   = round(Pram_Share_pct, 4),
    Bromo_Share_pct  = round(Bromo_Share_pct, 4),
    Tab_Share_Brazil = round(Tab_Share_Brazil, 4),
    Hosp_Share_Brazil = round(Hosp_Share_Brazil, 4),
    Tablets_per_Hosp = round(Tablets_per_Hosp, 0),
    Pram_mg_per_Hosp = round(Pram_mg_per_Hosp, 0),
    CFR_pct          = round(CFR_pct, 2)
  )

write.csv(regional_export, "data/tabnet_siasus_regional_equity_cost.csv", row.names = FALSE)

# ==============================================================================
# 3. MANDATORY CHECKSUMS (STOP IF ANY FAILS)
# ==============================================================================
expected_proc <- tibble::tribble(
  ~SIGTAP_Code, ~exp_2016_2025, ~exp_2015, ~exp_total,
  "0604030010",         549296,       336,     549632,
  "0604030045",       23291052,      8040,   23299092,
  "0604030053",      161192570,     51520,  161244090,
  "0604030061",      144868696,     50723,  144919419
)

proc_checks <- siasus_proc_region_year |>
  group_by(SIGTAP_Code) |>
  summarise(
    obs_2016_2025 = sum(Tablets[Year >= 2016L]),
    obs_2015      = sum(Tablets[Year == 2015L]),
    obs_total     = sum(Tablets),
    .groups = "drop"
  ) |>
  left_join(expected_proc, by = "SIGTAP_Code")

stopifnot(all(proc_checks$obs_2016_2025 == proc_checks$exp_2016_2025))
stopifnot(all(proc_checks$obs_2015      == proc_checks$exp_2015))
stopifnot(all(proc_checks$obs_total     == proc_checks$exp_total))

pram_subtotal_2016_2025 <- sum(siasus_2016_2025$Tablets_2016_2025[siasus_2016_2025$Drug == "Pramipexole"])
table2_total_2016_2025  <- sum(siasus_2016_2025$Tablets_2016_2025)
table3_total_2016_2025  <- sum(regional_equity_cost$Total_Tab)
res_2015_by_region <- siasus_proc_region_year |>
  filter(Year == 2015L) |>
  group_by(Region) |>
  summarise(Residual_2015 = sum(Tablets), .groups = "drop")
residual_2015_total <- sum(res_2015_by_region$Residual_2015)
north_2015 <- res_2015_by_region$Residual_2015[res_2015_by_region$Region == "North"]
consolidated_total <- sum(siasus_proc_region_year$Tablets)

stopifnot(pram_subtotal_2016_2025 == 329352318)
stopifnot(table2_total_2016_2025 == 329901614)
stopifnot(table3_total_2016_2025 == 329901614)
stopifnot(table2_total_2016_2025 == table3_total_2016_2025)
stopifnot(residual_2015_total == 110619)
stopifnot(north_2015 == 0)
stopifnot(consolidated_total == 330012233)
stopifnot(sum(regional_equity_cost$SIH_Hosp_2016_2025) == 11641)
stopifnot(sum(regional_equity_cost$SIH_Deaths_2016_2025) == 692)
stopifnot(sih_deaths_2015 == 5)

cat("=== MANDATORY CHECKSUMS: ALL PASSED ===\n")
cat("Cyproterone (0604120010) present? NO\n")
print(as.data.frame(proc_checks))
cat(sprintf("Pramipexole subtotal (2016-2025): %s\n", comma(pram_subtotal_2016_2025)))
cat(sprintf("Main checksum Table 2 == Table 3 (2016-2025): %s == %s\n",
            comma(table2_total_2016_2025), comma(table3_total_2016_2025)))
cat(sprintf("Residual 2015 total: %s (North = %s)\n", comma(residual_2015_total), comma(north_2015)))
cat("Residual 2015 by region:\n")
print(as.data.frame(res_2015_by_region))
cat(sprintf("Consolidated total (2016-2025 + 2015): %s\n", comma(consolidated_total)))
cat(sprintf("SIH/SUS (2016-2025): %s hospitalizations, %s deaths (2015 deaths excluded: %d)\n\n",
            comma(sum(regional_equity_cost$SIH_Hosp_2016_2025)),
            comma(sum(regional_equity_cost$SIH_Deaths_2016_2025)),
            sih_deaths_2015))

# ==============================================================================
# 4. BEFORE (2015-2025) VS. AFTER (STRICT 2016-2025) CASCADE SUMMARY
# ==============================================================================
summarize_strata <- function(df, label) {
  se_s <- df |> filter(Region %in% c("Southeast", "South"))
  se_s_tab_h <- sum(se_s$Total_Tab) / sum(se_s$SIH_Hosp_2016_2025)
  se_s_mg_h  <- sum(se_s$Pram_Active_mg) / sum(se_s$SIH_Hosp_2016_2025)
  se_s_cfr   <- 100 * sum(se_s$SIH_Deaths_2016_2025) / sum(se_s$SIH_Hosp_2016_2025)
  br_tab_h   <- sum(df$Total_Tab) / sum(df$SIH_Hosp_2016_2025)
  br_mg_h    <- sum(df$Pram_Active_mg) / sum(df$SIH_Hosp_2016_2025)
  br_cfr     <- 100 * sum(df$SIH_Deaths_2016_2025) / sum(df$SIH_Hosp_2016_2025)
  north      <- df |> filter(Region == "North")
  cat(sprintf("--- %s ---\n", label))
  for (i in seq_len(nrow(df))) {
    r <- df[i, ]
    cat(sprintf("  %-13s | Pram=%11s (%.4f%%) | Bromo=%7s | Active_mg=%13.2f | Tab/Hosp=%8.1f | mg/Hosp=%8.1f | CFR=%.2f%%\n",
                as.character(r$Region), comma(r$Pramipexole_Tab), r$Pram_Share_pct,
                comma(r$Bromocriptine_Tab), r$Pram_Active_mg, r$Tablets_per_Hosp, r$Pram_mg_per_Hosp, r$CFR_pct))
  }
  cat(sprintf("  %-13s | Pram=%11s (%.4f%%) | Bromo=%7s | Active_mg=%13.2f | Tab/Hosp=%8.1f | mg/Hosp=%8.1f | CFR=%.2f%%\n",
              "Brazil Total", comma(sum(df$Pramipexole_Tab)),
              100 * sum(df$Pramipexole_Tab) / sum(df$Total_Tab),
              comma(sum(df$Bromocriptine_Tab)), sum(df$Pram_Active_mg), br_tab_h, br_mg_h, br_cfr))
  cat(sprintf("  Pooled SE/S   | Tab/Hosp=%.1f | mg/Hosp=%.1f | CFR=%.2f%%\n", se_s_tab_h, se_s_mg_h, se_s_cfr))
  cat(sprintf("  North vs SE/S | Tab/Hosp=%+.2f%% | mg/Hosp=%+.2f%%\n\n",
              100 * (north$Tablets_per_Hosp - se_s_tab_h) / se_s_tab_h,
              100 * (north$Pram_mg_per_Hosp - se_s_mg_h) / se_s_mg_h))
}

summarize_strata(regional_cons_2015_2025, "BEFORE: Consolidated 2015-2025")
summarize_strata(regional_equity_cost, "AFTER: Strict 2016-2025")

# Global 5-region chi-square test on CFR (strictly 2016-2025)
chisq_global <- chisq.test(cbind(
  regional_equity_cost$SIH_Deaths_2016_2025,
  regional_equity_cost$SIH_Hosp_2016_2025 - regional_equity_cost$SIH_Deaths_2016_2025
))
cat(sprintf("Global 5-region Chi-square (CFR 2016-2025): X2 = %.2f, df = %d, p = %.4f\n",
            chisq_global$statistic, chisq_global$parameter, chisq_global$p.value))
cat(sprintf("TabNet Presented Value (Bromocriptine 2.5 mg, processing window 2016-2025): R$ %.2f\n",
            sum(regional_equity_cost$Bromocriptine_BRL)))

# ==============================================================================
# 5. FIGURE 7: ACTIVE PRAMIPEXOLE (mg/HOSP.) VS. IN-HOSPITAL CFR (%) (2016-2025)
# ==============================================================================
plot_df <- regional_equity_cost |>
  mutate(
    Region = factor(Region, levels = region_levels),
    Pram_mg_round = round(Pram_mg_per_Hosp, 0),
    Is_North = Region == "North"
  )

scale_factor <- 25000 / 11

p7 <- ggplot(plot_df, aes(x = Region)) +
  geom_col(aes(y = Pram_mg_per_Hosp, fill = Is_North), width = 0.58) +
  geom_text(
    aes(y = Pram_mg_per_Hosp / 2, label = paste0(comma(Pram_mg_round), " mg"), color = Is_North),
    fontface = "bold", size = 3.2, show.legend = FALSE
  ) +
  geom_line(aes(y = CFR_pct * scale_factor, group = 1), color = "#991b1b", linewidth = 1.1) +
  geom_point(aes(y = CFR_pct * scale_factor), color = "#991b1b", fill = "white", shape = 21, size = 3.2, stroke = 1.3) +
  geom_label(
    aes(y = CFR_pct * scale_factor + 1600, label = sprintf("%.2f%%", CFR_pct)),
    size = 3.0, fontface = "bold", fill = "white", color = "#991b1b", label.size = 0.25
  ) +
  scale_fill_manual(
    values = c("TRUE" = "#1e3a8a", "FALSE" = "#94a3b8"),
    labels = c("FALSE" = "Other macro-regions", "TRUE" = "North (lowest mg/hosp.)"),
    name = NULL
  ) +
  scale_color_manual(values = c("TRUE" = "white", "FALSE" = "#111111")) +
  scale_y_continuous(
    name = "Active Pramipexole (mg / hospitalization)",
    labels = comma,
    limits = c(0, 25000),
    sec.axis = sec_axis(~ . / scale_factor, name = "In-Hospital CFR (%)", labels = function(x) paste0(round(x, 0), "%"))
  ) +
  labs(
    title = "Active Pramipexole Dispensing vs. In-Hospital PD CFR by Region (2016–2025)",
    subtitle = sprintf("SIA/SUS Subgroup 0604 (4 codes, 2016–2025 by year of attendance) & SIH/SUS ICD-10 G20. Global CFR X2 = %.2f, df = %d, p = %.4f.",
                       chisq_global$statistic, chisq_global$parameter, chisq_global$p.value),
    x = NULL,
    caption = "Source: DATASUS/TabNet (strictly 2016–2025). Descriptive ecological pairing."
  ) +
  theme_minimal(base_size = 11.5) +
  theme(
    plot.title = element_text(face = "bold", size = 12.5, color = "#111111"),
    plot.subtitle = element_text(size = 9.0, color = "#4b5563", margin = margin(b = 8)),
    plot.caption = element_text(size = 8.2, color = "#6b7280", hjust = 0),
    legend.position = "bottom",
    panel.grid.minor = element_blank(),
    axis.title = element_text(face = "bold", color = "#1f2937")
  )

ggsave("figures/07_regional_pramipexole_cfr.png", p7, width = 9.2, height = 5.4, dpi = 300, bg = "white")

cat("Saved 4 CSVs in data/ and figures/07_regional_pramipexole_cfr.png successfully!\n")
