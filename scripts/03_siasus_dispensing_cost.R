# NeuroQuest 2026: Parkinson's Disease (CID-10 G20)
# Pillar 2B — Reproducible Brazil DATASUS/TabNet SIA/SUS Analysis
# Outpatient Dispensing (Subgroup 0604, 4-code subset), Cost-Reporting Audit,
# and Macro-Regional Access vs. SIH/SUS In-Hospital CFR (2015–2025)
#
# Sources:
#   - Tabela.PDF: SIA/SUS Quantidade aprovada por Procedimento e Ano atendimento
#   - sia_cnv_qabr21474145_229_1_115.PDF: SIA/SUS Valor apresentado (2016–2025)
#   - SIH/SUS ICD-10 G20 hospitalizations & deaths (from 01_tabnet_rwe_analysis.R)

suppressPackageStartupMessages({
  library(dplyr)
  library(tidyr)
  library(ggplot2)
  library(scales)
})

dir.create("data", showWarnings = FALSE, recursive = TRUE)
dir.create("figures", showWarnings = FALSE, recursive = TRUE)

# ==============================================================================
# 1. ANNUAL SIA/SUS APPROVED QUANTITY (2015–2025, from Tabela.PDF)
# ==============================================================================
siasus_annual <- tibble::tribble(
  ~SIGTAP_Code, ~Procedure,               ~Drug,          ~Strength_mg, ~`2015`, ~`2016`,   ~`2017`,   ~`2018`,   ~`2019`,   ~`2020`,   ~`2021`,   ~`2022`,   ~`2023`,   ~`2024`,   ~`2025`,
  "0604030010", "Bromocriptine 2.5 mg",   "Bromocriptine", 2.500,          336,  172963,   145620,   138705,    41131,    30778,    19413,      686,        0,        0,        0,
  "0604030045", "Pramipexole 0.125 mg",   "Pramipexole",   0.125,         8040, 1899795,  1949703,  1924940,  1985426,  2068775,  2197015,  2403883,  2595081,  2990811,  3275623,
  "0604030053", "Pramipexole 0.25 mg",    "Pramipexole",   0.250,        51520, 15864137, 16612504, 15940902, 13544821, 15399201, 13878123, 16257369, 16960460, 18156068, 18578985,
  "0604030061", "Pramipexole 1 mg",       "Pramipexole",   1.000,        50723, 14314406, 15117094, 14730607, 13006803, 14281652, 12971321, 14914911, 14748331, 15295376, 15488195
)

write.csv(siasus_annual, "data/tabnet_siasus_annual_2015_2025.csv", row.names = FALSE)

# Reshape and summarize 2016–2025 (excluding 110,619 residual 2015 tablets)
siasus_long <- siasus_annual |>
  pivot_longer(cols = matches("^20[0-9]{2}$"), names_to = "Year", values_to = "Tablets") |>
  mutate(Year = as.integer(Year))

residual_2015 <- siasus_long |>
  filter(Year == 2015) |>
  summarise(Total_2015 = sum(Tablets)) |>
  pull(Total_2015)

siasus_2016_2025 <- siasus_long |>
  filter(Year >= 2016) |>
  group_by(SIGTAP_Code, Procedure, Drug, Strength_mg) |>
  summarise(
    Tablets_2016_2025 = sum(Tablets),
    Vol_2016          = Tablets[Year == 2016],
    Vol_2025          = Tablets[Year == 2025],
    Change_pct        = ifelse(Vol_2016 > 0, 100 * (Vol_2025 - Vol_2016) / Vol_2016, NA_real_),
    .groups = "drop"
  ) |>
  mutate(
    Share_pct = 100 * Tablets_2016_2025 / sum(Tablets_2016_2025),
    Presented_Value_BRL = ifelse(SIGTAP_Code == "0604030010", 885971.07, NA_real_),
    Cost_Reporting_Status = ifelse(
      SIGTAP_Code == "0604030010",
      "Reported in TabNet SIA/SUS",
      "Unreported in TabNet SIA/SUS (administrative gap)"
    )
  )

write.csv(siasus_2016_2025, "data/tabnet_siasus_annual_summary_2016_2025.csv", row.names = FALSE)

# Consolidated 2015–2025 totals & national active Pramipexole mass (mg)
cons_totals <- siasus_long |>
  group_by(SIGTAP_Code, Drug, Strength_mg) |>
  summarise(Tablets_2015_2025 = sum(Tablets), .groups = "drop")

nat_pram_mass_mg <- cons_totals |>
  filter(Drug == "Pramipexole") |>
  summarise(Total_mg = sum(Tablets_2015_2025 * Strength_mg)) |>
  pull(Total_mg)

pram_2016_2025 <- siasus_2016_2025 |> filter(Drug == "Pramipexole")
bromo_2016_2025 <- siasus_2016_2025 |> filter(Drug == "Bromocriptine")

cat("=== SIA/SUS ANNUAL SERIES CHECKS (Tabela.PDF) ===\n")
cat(sprintf("Residual 2015 tablets (excluded from annual 2016-2025): %s\n", comma(residual_2015)))
cat(sprintf("Total 2016-2025 tablets: %s\n", comma(sum(siasus_2016_2025$Tablets_2016_2025))))
cat(sprintf("  Pramipexole (3 codes): %s (%.2f%%, 2016->2025: %+.2f%%)\n",
            comma(sum(pram_2016_2025$Tablets_2016_2025)),
            100 * sum(pram_2016_2025$Tablets_2016_2025) / sum(siasus_2016_2025$Tablets_2016_2025),
            100 * (sum(pram_2016_2025$Vol_2025) - sum(pram_2016_2025$Vol_2016)) / sum(pram_2016_2025$Vol_2016)))
cat(sprintf("  Bromocriptine 2.5 mg : %s (%.2f%%, 2016=%s -> 2025=%s)\n",
            comma(sum(bromo_2016_2025$Tablets_2016_2025)),
            100 * sum(bromo_2016_2025$Tablets_2016_2025) / sum(siasus_2016_2025$Tablets_2016_2025),
            comma(sum(bromo_2016_2025$Vol_2016)),
            comma(sum(bromo_2016_2025$Vol_2025))))
cat(sprintf("Consolidated 2015-2025 total tablets: %s\n", comma(sum(cons_totals$Tablets_2015_2025))))
cat(sprintf("National active Pramipexole mass (2015-2025): %s mg\n\n", comma(nat_pram_mass_mg)))

# ==============================================================================
# 2. MACRO-REGIONAL CONSOLIDATED DISPENSING, COST AUDIT & SIH/SUS BURDEN
# ==============================================================================
regional_equity_cost <- tibble::tribble(
  ~Region,         ~Pramipexole_Tab, ~Bromocriptine_Tab, ~Bromocriptine_BRL, ~Pramipexole_BRL, ~SIH_Hosp_2016_2025, ~SIH_Deaths_2016_2025, ~Pram_mg_per_Hosp,
  "North",                 7293799,                 60,              82.80,         NA_real_,                 358,                    31,             12404,
  "Northeast",            48378776,              17747,           26982.36,         NA_real_,                1729,                   123,             16333,
  "Southeast",           173717748,             414193,          662177.39,         NA_real_,                6120,                   341,             15346,
  "South",                80683949,              82016,          138348.20,         NA_real_,                2836,                   158,             17256,
  "Central-West",         19388329,              35616,           58380.32,         NA_real_,                 598,                    39,             21078
) |>
  mutate(
    Total_Tab        = Pramipexole_Tab + Bromocriptine_Tab,
    Pram_Share_pct   = 100 * Pramipexole_Tab / Total_Tab,
    Bromo_Share_pct  = 100 * Bromocriptine_Tab / Total_Tab,
    Tab_Share_Brazil = 100 * Total_Tab / sum(Total_Tab),
    Hosp_Share_Brazil = 100 * SIH_Hosp_2016_2025 / sum(SIH_Hosp_2016_2025),
    Tablets_per_Hosp = round(Total_Tab / SIH_Hosp_2016_2025, 0),
    CFR_pct          = round(100 * SIH_Deaths_2016_2025 / SIH_Hosp_2016_2025, 2)
  )

write.csv(regional_equity_cost, "data/tabnet_siasus_regional_equity_cost.csv", row.names = FALSE)

# Pooled Southeast + South reference stratum
se_s <- regional_equity_cost |> filter(Region %in% c("Southeast", "South"))
se_s_tab_per_hosp <- sum(se_s$Total_Tab) / sum(se_s$SIH_Hosp_2016_2025)
se_s_mg_per_hosp  <- sum(se_s$Pram_mg_per_Hosp * se_s$SIH_Hosp_2016_2025) / sum(se_s$SIH_Hosp_2016_2025)
se_s_cfr          <- 100 * sum(se_s$SIH_Deaths_2016_2025) / sum(se_s$SIH_Hosp_2016_2025)

north <- regional_equity_cost |> filter(Region == "North")
tab_gap_pct <- 100 * (north$Tablets_per_Hosp - se_s_tab_per_hosp) / se_s_tab_per_hosp
mg_gap_pct  <- 100 * (north$Pram_mg_per_Hosp - se_s_mg_per_hosp) / se_s_mg_per_hosp

# Global 5-region chi-square test on CFR
chisq_global <- chisq.test(cbind(
  regional_equity_cost$SIH_Deaths_2016_2025,
  regional_equity_cost$SIH_Hosp_2016_2025 - regional_equity_cost$SIH_Deaths_2016_2025
))

cat("=== REGIONAL CONSOLIDATED EQUITY & COST AUDIT ===\n")
cat(sprintf("Consolidated Total Tablets (2015-2025): %s\n", comma(sum(regional_equity_cost$Total_Tab))))
cat(sprintf("  Pramipexole: %s | Bromocriptine: %s\n",
            comma(sum(regional_equity_cost$Pramipexole_Tab)),
            comma(sum(regional_equity_cost$Bromocriptine_Tab))))
cat(sprintf("TabNet Presented Value (Bromocriptine 2.5 mg, 2016-2025): R$ %.2f\n",
            sum(regional_equity_cost$Bromocriptine_BRL)))
cat("TabNet Presented Value (Pramipexole 0.125/0.25/1 mg): UNREPORTED (NA)\n")
cat(sprintf("Pooled Southeast/South: %.0f tablets/hosp | %.0f mg/hosp | %.2f%% CFR\n",
            se_s_tab_per_hosp, se_s_mg_per_hosp, se_s_cfr))
cat(sprintf("North vs. Pooled SE/S: %+.1f%% tablets/hosp | %+.1f%% mg/hosp\n",
            tab_gap_pct, mg_gap_pct))
cat(sprintf("Global 5-region Chi-square (CFR): X2 = %.2f, df = %d, p = %.4f\n\n",
            chisq_global$statistic, chisq_global$parameter, chisq_global$p.value))

# ==============================================================================
# 3. FIGURE 7: ACTIVE PRAMIPEXOLE (mg/HOSP.) VS. IN-HOSPITAL CFR (%) BY REGION
# ==============================================================================
plot_df <- regional_equity_cost |>
  mutate(
    Region = factor(Region, levels = c("North", "Northeast", "Southeast", "South", "Central-West")),
    Is_North = Region == "North"
  )

scale_factor <- 25000 / 11

p7 <- ggplot(plot_df, aes(x = Region)) +
  geom_col(aes(y = Pram_mg_per_Hosp, fill = Is_North), width = 0.58) +
  geom_text(
    aes(y = Pram_mg_per_Hosp / 2, label = paste0(comma(Pram_mg_per_Hosp), " mg"), color = Is_North),
    fontface = "bold", size = 3.2, show.legend = FALSE
  ) +
  geom_line(aes(y = CFR_pct * scale_factor, group = 1), color = "#1B2A4A", linewidth = 1.1) +
  geom_point(aes(y = CFR_pct * scale_factor), color = "#1B2A4A", fill = "white", shape = 21, size = 3.2, stroke = 1.3) +
  geom_label(
    aes(y = CFR_pct * scale_factor + 1600, label = sprintf("%.2f%%", CFR_pct)),
    size = 3.0, fontface = "bold", fill = "white", color = "#1B2A4A", label.size = 0.25
  ) +
  scale_fill_manual(
    values = c("TRUE" = "#C084FC", "FALSE" = "#6D28D9"),
    labels = c("FALSE" = "Other macro-regions", "TRUE" = "North (lowest mg/hosp.)"),
    name = NULL
  ) +
  scale_color_manual(values = c("TRUE" = "#140921", "FALSE" = "white")) +
  scale_y_continuous(
    name = "Active Pramipexole (mg / hospitalization)",
    labels = comma,
    limits = c(0, 25000),
    sec.axis = sec_axis(~ . / scale_factor, name = "In-Hospital CFR (%)", labels = function(x) paste0(round(x, 0), "%"))
  ) +
  labs(
    title = "Active Pramipexole Access vs. In-Hospital PD Lethality by Brazilian Region",
    subtitle = sprintf("SIA/SUS Subgroup 0604 (4 codes) & SIH/SUS ICD-10 G20 (2016-2025). Global 5-region CFR X2 = %.2f, df = %d, p = %.4f.",
                       chisq_global$statistic, chisq_global$parameter, chisq_global$p.value),
    x = NULL,
    caption = "Source: DATASUS/TabNet (SIA/SUS consolidated 2015-2025 & SIH/SUS 2016-2025). Descriptive ecological pairing."
  ) +
  theme_minimal(base_size = 11.5) +
  theme(
    plot.title = element_text(face = "bold", size = 13, color = "#1B2A4A"),
    plot.subtitle = element_text(size = 9.5, color = "#4A5568", margin = margin(b = 8)),
    plot.caption = element_text(size = 8.2, color = "#718096", hjust = 0),
    legend.position = "bottom",
    panel.grid.minor = element_blank(),
    axis.title = element_text(face = "bold", color = "#2D3748")
  )

ggsave("figures/07_regional_pramipexole_cfr.png", p7, width = 9.2, height = 5.4, dpi = 300, bg = "white")

cat("Saved 3 SIA/SUS CSVs in data/ and figures/07_regional_pramipexole_cfr.png successfully!\n")
