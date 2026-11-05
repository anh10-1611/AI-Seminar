# Seminar report workload

Report source: `src/main.tex`.

Assumption: “I” refers to Bao-Minh-Triet Nguyen, the first listed author.

| Member | Writing responsibility | Required deliverables |
| --- | --- | --- |
| **Bao-Minh-Triet Nguyen** | Abstract; I. Introduction; V. Conclusion | Motivation, guiding question, objectives and scope; final abstract and conclusion based on verified results. |
| **Minh-Thuan Le** | II. Background and Paper Review; III-A. Variables, Ranges, and Assumptions; III-B. Membership-Function Design; III-C. Complete Rule Base; IV-C. Rule Coverage, Conflicts, and Sensitivity | Review of Zadeh and Mamdani–Assilian; crisp versus fuzzy membership and probability distinction; three sets per variable with formulas and numerical parameters; membership plots; complete nine-rule table with rationale; coverage and conflict analysis. |
| **Vo-Khang-Duy Pham** | III-D. Mamdani Inference and Defuzzification; III-E. Complete Manual Inference Calculation; III-F. Crisp-Threshold Baseline and Comparison Protocol; III-G. Sensitivity-Study Protocol; IV-A. Five-Case Baseline Comparison; IV-B. Effect of the Rule or Membership Change; IV-D. Limitations and Applicability | Explained inference equations; one complete multiple-rule calculation; clipped and aggregated output plot with centroid; explicit crisp baseline; five-case comparison including boundaries; one rule or membership change with recalculated outputs; limitations of the static mapping. |

## Handoffs and working order

1. **Thuan defines the model first:** share linguistic labels, numerical membership parameters, endpoint behavior, and all nine rule consequents with Duy. Use the required ranges: temperature 0–40 °C, humidity 0–100%, and command 0–100%.
2. **Thuan and Duy agree on the evaluation:** select five input pairs, including boundary cases and a pair activating multiple rules; define the crisp baseline, uniform centroid grid, and one sensitivity change. Keep the original model fixed during the comparison.
3. **Duy computes and documents the evidence:** provide the worked calculation, positive centroid denominator, plots, and original/baseline/modified outputs. Programming is optional; calculations must be reproducible.
4. **Cross-check:** Thuan checks that Duy's calculations match the model and rules. Duy checks membership coverage and rule-table completeness. Thuan uses the numerical findings in IV-C; Duy owns the detailed sensitivity results in IV-B.
5. **Triet finishes the synthesis:** draft the Introduction early, then write the Abstract and Conclusion after the other sections and numerical results are ready.

## Shared responsibilities

- Each author supplies citations for their own claims, equations, figures, and tables. Distinguish published findings from team-designed examples.
- Thuan checks the two paper-reference entries; Duy checks numerical consistency across equations, plots, and tables; Triet integrates the final report and checks the 6–10-page content requirement.
- Each author records their actual AI/computational tool use and verification steps. Triet consolidates these into **Tool Use and Verification**.
- For the presentation, Thuan covers foundations and model design; Duy covers inference, comparisons, and limitations; Triet covers motivation, objectives, and conclusions. Each member prepares to answer at least one question.
- Do not claim energy savings or closed-loop stability from this static fan-speed mapping alone.
