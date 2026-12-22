# NeuroQuest 2026: Parkinson's Disease (CID-10 G20)
# Reproducible R Analysis: NeuroDataSets + Brazil DATASUS/TabNet RWE

suppressPackageStartupMessages({
  library(NeuroDataSets)
  library(dplyr)
  library(tidyr)
  library(ggplot2)
  library(scales)
})

dir.create("data", showWarnings = FALSE, recursive = TRUE)
dir.create("figures", showWarnings = FALSE, recursive = TRUE)

# ==============================================================================
# 1. SAVE CLEANED TABNET DATASETS (CSV)
# ==============================================================================
hosp_reg_yr <- tibble::tribble(
  ~Region,         ~`2016`, ~`2017`, ~`2018`, ~`2019`, ~`2020`, ~`2021`, ~`2022`, ~`2023`, ~`2024`, ~`2025`,
  "Norte",              33,      26,      31,      42,      23,      35,      31,      44,      43,      50,
  "Nordeste",          194,     168,     148,     139,     138,     129,     170,     183,     219,     241,
  "Sudeste",           714,     639,     609,     616,     436,     466,     537,     643,     742,     718,
  "Sul",               309,     274,     253,     269,     224,     232,     301,     324,     345,     305,
  "Centro-Oeste",       70,      51,      79,      63,      34,      37,      59,      66,      64,      75
)

deaths_reg_yr <- tibble::tribble(
  ~Region,         ~`2015`, ~`2016`, ~`2017`, ~`2018`, ~`2019`, ~`2020`, ~`2021`, ~`2022`, ~`2023`, ~`2024`, ~`2025`,
  "Norte",               1,       1,       1,       4,       4,       1,       4,       5,       4,       2,       5,
  "Nordeste",            0,       9,       6,      10,      14,      12,       6,      16,      14,      19,      17,
  "Sudeste",             3,      36,      33,      26,      23,      25,      30,      35,      41,      50,      42,
  "Sul",                 1,      13,       7,      14,       8,      17,      17,      20,      24,      17,      21,
  "Centro-Oeste",        0,       3,       1,       3,       4,       3,       4,       3,       8,       6,       4
)

age_sex <- tibble::tribble(
  ~AgeGroup, ~Male, ~Female,
  "<1",         4,      5,
  "1-4",        6,      4,
  "5-9",        3,      4,
  "10-14",     16,      2,
  "15-19",     12,     12,
  "20-24",     26,      7,
  "25-29",     29,     16,
  "30-34",     28,     29,
  "35-39",     66,     27,
  "40-44",    143,     82,
  "45-49",    323,    183,
  "50-54",    595,    225,
  "55-59",    798,    387,
  "60-64",    889,    482,
  "65-69",   1094,    522,
  "70-74",   1021,    672,
  "75-79",    914,    742,
  "80+",     1118,   1155
)

deaths_race_reg <- tibble::tribble(
  ~Region,         ~Yellow, ~White, ~Brown, ~Black, ~Missing,
  "Norte",               4,      4,     18,      1,        5,
  "Nordeste",            1,     13,     74,      8,       27,
  "Sudeste",             3,    196,     92,     19,       34,
  "Sul",                 3,    124,      7,      7,       18,
  "Centro-Oeste",        0,      6,     23,      2,        8
)

write.csv(hosp_reg_yr,     "data/tabnet_g20_hosp_region_year.csv",   row.names = FALSE)
write.csv(deaths_reg_yr,   "data/tabnet_g20_deaths_region_year.csv", row.names = FALSE)
write.csv(age_sex,         "data/tabnet_g20_hosp_age_sex.csv",       row.names = FALSE)
write.csv(deaths_race_reg, "data/tabnet_g20_deaths_race_region.csv", row.names = FALSE)

# ==============================================================================
# 2. RESHAPE & COMPUTE ANALYTICAL METRICS (2016-2025 MATCHED WINDOW)
# ==============================================================================
hosp_long <- hosp_reg_yr |>
  pivot_longer(-Region, names_to = "Year", values_to = "Hospitalizations") |>
  mutate(Year = as.integer(Year))

deaths_long <- deaths_reg_yr |>
  select(-`2015`) |>
  pivot_longer(-Region, names_to = "Year", values_to = "Deaths") |>
  mutate(Year = as.integer(Year))

combined_ry <- hosp_long |>
  left_join(deaths_long, by = c("Region", "Year")) |>
  mutate(
    CFR = 100 * Deaths / Hospitalizations,
    Period = case_when(
      Year <= 2019 ~ "Pre-COVID (2016-2019)",
      Year <= 2021 ~ "COVID-19 (2020-2021)",
      TRUE         ~ "Post-COVID (2022-2025)"
    )
  )

national_yr <- combined_ry |>
  group_by(Year) |>
  summarise(
    Hospitalizations = sum(Hospitalizations),
    Deaths = sum(Deaths),
    CFR = 100 * Deaths / Hospitalizations,
    .groups = "drop"
  )

regional_summary <- combined_ry |>
  group_by(Region) |>
  summarise(
    Hospitalizations = sum(Hospitalizations),
    Deaths = sum(Deaths),
    CFR = 100 * Deaths / Hospitalizations,
    .groups = "drop"
  ) |>
  rowwise() |>
  mutate(
    CI_low  = 100 * binom.test(Deaths, Hospitalizations)$conf.int[1],
    CI_high = 100 * binom.test(Deaths, Hospitalizations)$conf.int[2]
  ) |>
  ungroup() |>
  arrange(desc(CFR))

period_summary <- national_yr |>
  mutate(
    Period = case_when(
      Year <= 2019 ~ "Pre-COVID (2016-2019)",
      Year <= 2021 ~ "COVID-19 (2020-2021)",
      TRUE         ~ "Post-COVID (2022-2025)"
    )
  ) |>
  group_by(Period) |>
  summarise(
    Mean_Hosp   = mean(Hospitalizations),
    Mean_Deaths = mean(Deaths),
    Pooled_CFR  = 100 * sum(Deaths) / sum(Hospitalizations),
    .groups = "drop"
  )

# Print key statistics
cat("=== NATIONAL TOTALS (2016-2025) ===\n")
cat("Total Hospitalizations:", sum(national_yr$Hospitalizations), "\n")
cat("Total Deaths (2016-2025):", sum(national_yr$Deaths), "\n")
cat(sprintf("Overall CFR (2016-2025): %.2f%%\n\n", 100 * sum(national_yr$Deaths) / sum(national_yr$Hospitalizations)))

cat("=== PERIOD SUMMARY ===\n")
print(period_summary)
cat("\n=== REGIONAL SUMMARY (SORTED BY CFR) ===\n")
print(regional_summary)

# Chi-square test for CFR differences across regions
chisq_reg <- chisq.test(cbind(regional_summary$Deaths, regional_summary$Hospitalizations - regional_summary$Deaths))
cat(sprintf("\nChi-square test (CFR across regions): X2 = %.2f, df = %d, p = %.4f\n",
            chisq_reg$statistic, chisq_reg$parameter, chisq_reg$p.value))

# Linear trend test for national CFR over time
lm_cfr <- lm(CFR ~ Year, data = national_yr)
cat(sprintf("Linear trend in national CFR (2016-2025): slope = %+.2f%% pts/yr, R2 = %.3f, p = %.4f\n",
            coef(lm_cfr)[2], summary(lm_cfr)$r.squared, summary(lm_cfr)$coefficients[2, 4]))

# ==============================================================================
# 3. THEME & COLOR PALETTE
# ==============================================================================
theme_nq <- theme_minimal(base_size = 12) +
  theme(
    plot.title    = element_text(face = "bold", size = 14, color = "#1B2A4A"),
    plot.subtitle = element_text(size = 10.5, color = "#4A5568", margin = margin(b = 10)),
    plot.caption  = element_text(size = 8.5, color = "#718096", hjust = 0, margin = margin(t = 8)),
    panel.grid.minor = element_blank(),
    legend.position = "bottom",
    axis.title = element_text(face = "bold", color = "#2D3748")
  )

reg_colors <- c(
  "Sudeste"      = "#1B4F72",
  "Sul"          = "#2E86C1",
  "Nordeste"     = "#D48806",
  "Centro-Oeste" = "#1E8449",
  "Norte"        = "#B03A2E"
)

# ==============================================================================
# FIGURE 1: DOPAMINE AGONISTS FOREST PLOT (NeuroDataSets)
# ==============================================================================
data(parkinsons_dopamine_list)
pd_df <- tibble::tibble(
  Study   = paste0("Study ", parkinsons_dopamine_list$Study),
  Treat   = parkinsons_dopamine_list$Treat,
  Outcome = parkinsons_dopamine_list$Outcomes,
  SE      = parkinsons_dopamine_list$SE
) |>
  mutate(
    CI_low  = Outcome - 1.96 * SE,
    CI_high = Outcome + 1.96 * SE
  )

# Compute contrast vs Placebo within each study where Placebo is present
study_placebo <- pd_df |>
  filter(Treat == "Placebo") |>
  select(Study, p_out = Outcome, p_se = SE)

contrasts <- pd_df |>
  filter(Treat != "Placebo") |>
  inner_join(study_placebo, by = "Study") |>
  mutate(
    Diff    = Outcome - p_out,
    Diff_SE = sqrt(SE^2 + p_se^2),
    CI_low  = Diff - 1.96 * Diff_SE,
    CI_high = Diff + 1.96 * Diff_SE,
    Label   = paste0(Treat, " (", Study, ")")
  )

cat("\n=== PARKINSONS DOPAMINE AGONIST CONTRASTS VS PLACEBO ===\n")
print(contrasts |> select(Study, Treat, Diff, Diff_SE, CI_low, CI_high))

p1 <- ggplot(contrasts, aes(x = Diff, y = reorder(Label, -Diff), color = Treat)) +
  geom_vline(xintercept = 0, linetype = "dashed", color = "#718096", linewidth = 0.7) +
  geom_errorbarh(aes(xmin = CI_low, xmax = CI_high), height = 0.22, linewidth = 0.9) +
  geom_point(size = 3.5) +
  scale_color_brewer(palette = "Dark2", name = "Dopamine Agonist") +
  labs(
    title    = "Dopamine Agonists vs. Placebo in Parkinson's Disease Trials",
    subtitle = "Mean difference (95% CI) in direct placebo-controlled arms; more negative values indicate greater symptom reduction",
    x        = "Mean Difference vs. Placebo (95% CI)",
    y        = NULL,
    caption  = "Source: NeuroDataSets R package (parkinsons_dopamine_list). Direct study-level contrasts where Placebo arm is present."
  ) +
  theme_nq

ggsave("figures/01_dopamine_agonists_forest.png", p1, width = 9, height = 5, dpi = 300, bg = "white")

# ==============================================================================
# FIGURE 2: NATIONAL HOSPITALIZATIONS & CASE-FATALITY RATE (2016-2025)
# ==============================================================================
scale_factor <- max(national_yr$Hospitalizations) / max(national_yr$CFR)

p2 <- ggplot(national_yr, aes(x = Year)) +
  annotate("rect", xmin = 2019.5, xmax = 2021.5, ymin = -Inf, ymax = Inf,
           fill = "#E53E3E", alpha = 0.08) +
  annotate("text", x = 2020.5, y = max(national_yr$Hospitalizations) * 1.07,
           label = "COVID-19\nDisruption", size = 3.1, color = "#B03A2E", fontface = "bold") +
  geom_col(aes(y = Hospitalizations), fill = "#2E86C1", alpha = 0.78, width = 0.65) +
  geom_line(aes(y = CFR * scale_factor, color = "Case-Fatality Rate (%)"), linewidth = 1.2) +
  geom_point(aes(y = CFR * scale_factor, color = "Case-Fatality Rate (%)"), size = 3) +
  scale_x_continuous(breaks = 2016:2025) +
  scale_y_continuous(
    name = "Hospitalizations (n)",
    labels = comma,
    limits = c(0, max(national_yr$Hospitalizations) * 1.15),
    sec.axis = sec_axis(~ . / scale_factor, name = "Case-Fatality Rate (%)")
  ) +
  scale_color_manual(values = c("Case-Fatality Rate (%)" = "#B03A2E"), name = NULL) +
  labs(
    title    = "Parkinson's Disease (G20) in Brazil: Admissions vs. Case-Fatality Rate",
    subtitle = "SIH/SUS (2016-2025): Hospitalizations dipped 24% in 2020 before rebounding, while CFR rose steadily",
    x        = "Year",
    caption  = "Source: Brazil DATASUS / TabNet (SIH/SUS, CID-10 G20, 2016-2025). N = 11,641 hospitalizations; 692 in-hospital deaths."
  ) +
  theme_nq

ggsave("figures/02_brazil_temporal_cfr.png", p2, width = 9.5, height = 5.5, dpi = 300, bg = "white")

# ==============================================================================
# FIGURE 3: REGIONAL HOSPITALIZATION TRENDS (2016-2025)
# ==============================================================================
p3 <- ggplot(combined_ry, aes(x = Year, y = Hospitalizations, color = Region)) +
  annotate("rect", xmin = 2019.5, xmax = 2021.5, ymin = -Inf, ymax = Inf,
           fill = "#E53E3E", alpha = 0.06) +
  geom_line(linewidth = 1.1) +
  geom_point(size = 2.2) +
  facet_wrap(~ Region, scales = "free_y", ncol = 3) +
  scale_x_continuous(breaks = seq(2016, 2024, 2)) +
  scale_color_manual(values = reg_colors, guide = "none") +
  labs(
    title    = "Regional Hospitalization Trends for Parkinson's Disease (G20)",
    subtitle = "Free y-scales highlight each region's COVID-19 disruption (2020-2021) and post-pandemic rebound",
    x        = "Year",
    y        = "Hospitalizations (n)",
    caption  = "Source: Brazil DATASUS / TabNet (SIH/SUS, CID-10 G20, 2016-2025)."
  ) +
  theme_nq

ggsave("figures/03_regional_trends.png", p3, width = 10, height = 5.8, dpi = 300, bg = "white")

# ==============================================================================
# FIGURE 4: REGIONAL CASE-FATALITY RATE WITH 95% CIs
# ==============================================================================
nat_cfr <- 100 * sum(national_yr$Deaths) / sum(national_yr$Hospitalizations)

p4 <- ggplot(regional_summary, aes(x = CFR, y = reorder(Region, CFR), color = Region)) +
  geom_vline(xintercept = nat_cfr, linetype = "dashed", color = "#4A5568", linewidth = 0.8) +
  geom_errorbarh(aes(xmin = CI_low, xmax = CI_high), height = 0.2, linewidth = 1.0) +
  geom_point(size = 4) +
  geom_text(aes(label = sprintf("%.2f%% (n=%d/%s)", CFR, Deaths, comma(Hospitalizations))),
            vjust = -1.2, size = 3.2, show.legend = FALSE) +
  scale_color_manual(values = reg_colors, guide = "none") +
  scale_x_continuous(limits = c(3, 13), labels = function(x) paste0(x, "%")) +
  labs(
    title    = "In-Hospital Case-Fatality Rate by Brazilian Region (2016-2025)",
    subtitle = sprintf("Exact 95%% binomial CIs; dashed line = national average (%.2f%%). Norte & Nordeste exceed Sudeste/Sul.", nat_cfr),
    x        = "Case-Fatality Rate (Deaths / Hospitalizations, %)",
    y        = NULL,
    caption  = sprintf("Source: Brazil DATASUS / TabNet (SIH/SUS, CID-10 G20, 2016-2025). Chi-square p = %.4f.", chisq_reg$p.value)
  ) +
  theme_nq

ggsave("figures/04_regional_cfr_comparison.png", p4, width = 9, height = 5, dpi = 300, bg = "white")

# ==============================================================================
# FIGURE 5: AGE x SEX DEMOGRAPHIC PYRAMID
# ==============================================================================
age_levels <- age_sex$AgeGroup
age_pyr <- age_sex |>
  mutate(AgeGroup = factor(AgeGroup, levels = age_levels)) |>
  pivot_longer(c(Male, Female), names_to = "Sex", values_to = "Count") |>
  mutate(PlotCount = if_else(Sex == "Male", -Count, Count))

p5 <- ggplot(age_pyr, aes(x = PlotCount, y = AgeGroup, fill = Sex)) +
  geom_col(width = 0.8) +
  scale_x_continuous(labels = function(x) comma(abs(x)), limits = c(-1300, 1300)) +
  scale_fill_manual(values = c("Male" = "#1B4F72", "Female" = "#C0392B")) +
  labs(
    title    = "Parkinson's Disease (G20) Hospitalizations by Age Group and Sex",
    subtitle = "Males account for 60.9% of admissions overall (7,085 vs. 4,556), crossing over only at age 80+",
    x        = "Hospitalizations (n)",
    y        = "Age Group (years)",
    caption  = "Source: Brazil DATASUS / TabNet (SIH/SUS, CID-10 G20, 2016-2025). Total N = 11,641."
  ) +
  theme_nq

ggsave("figures/05_age_sex_pyramid.png", p5, width = 9, height = 6, dpi = 300, bg = "white")

# ==============================================================================
# FIGURE 6: IN-HOSPITAL DEATHS BY RACE/COLOR ACROSS REGIONS
# ==============================================================================
race_long <- deaths_race_reg |>
  pivot_longer(-Region, names_to = "Race", values_to = "Deaths") |>
  mutate(
    Race = recode(Race,
      "White"   = "Branca (White)",
      "Brown"   = "Parda (Brown)",
      "Black"   = "Preta (Black)",
      "Yellow"  = "Amarela (Yellow)",
      "Missing" = "Sem informação (Missing)"
    ),
    Race = factor(Race, levels = c("Branca (White)", "Parda (Brown)", "Preta (Black)",
                                   "Amarela (Yellow)", "Sem informação (Missing)"))
  )

p6 <- ggplot(race_long, aes(x = Region, y = Deaths, fill = Race)) +
  geom_col(position = "fill", width = 0.68) +
  scale_y_continuous(labels = percent_format()) +
  scale_fill_manual(values = c(
    "Branca (White)"           = "#2E86C1",
    "Parda (Brown)"            = "#D48806",
    "Preta (Black)"            = "#1B2A4A",
    "Amarela (Yellow)"         = "#1E8449",
    "Sem informação (Missing)" = "#A0AEC0"
  ), name = "Race / Color") +
  labs(
    title    = "In-Hospital Parkinson's Deaths (G20) by Race/Color and Region",
    subtitle = "Regional composition reflects Brazil's demographic diversity and highlights missing-data gaps (13.2% overall)",
    x        = "Region",
    y        = "Share of In-Hospital Deaths",
    caption  = "Source: Brazil DATASUS / TabNet (SIH/SUS, CID-10 G20, 2015-2025). Total N = 697 deaths."
  ) +
  theme_nq

ggsave("figures/06_race_region_distribution.png", p6, width = 9.2, height = 5.4, dpi = 300, bg = "white")

cat("\nALL 6 FIGURES SAVED SUCCESSFULLY!\n")
