# Update src/main.tex with Duy's content

with open('src/main.tex', 'r', encoding='utf-8') as f:
    text = f.read()

# Replace III-D through III-G, IV-A, IV-B, IV-D
# Let's inspect boundaries
start_marker = "% Owner: Vo-Khang-Duy Pham. Define symbols and the actual centroid grid.\n\\subsection{Mamdani Inference and Defuzzification}"

# Check if start_marker in text
if start_marker not in text:
    # Try with CRLF
    start_marker = start_marker.replace('\n', '\r\n')

assert start_marker in text, "start_marker not found"

end_marker_1 = """% Owner: Minh-Thuan Le. Use Duy's verified sensitivity results for analysis.
% Reviewer: Vo-Khang-Duy Pham checks coverage and rule-table completeness.
\\subsection{Rule Coverage, Conflicts, and Sensitivity}
\\assignment{Minh-Thuan Le, using Duy's verified results.
Vo-Khang-Duy Pham reviews coverage and rule-table completeness.}
\\placeholder{Assess coverage across the input domain, simultaneous
activation of different consequents, overlap effects, sensitivity to
parameters, and sensitivity to the discrete centroid grid. Explain how
max aggregation handles competing outputs and what it does not resolve.}"""

if end_marker_1 not in text:
    end_marker_1 = end_marker_1.replace('\n', '\r\n')

assert end_marker_1 in text, "end_marker_1 not found"

part1_replacement = """% Owner: Vo-Khang-Duy Pham. Define symbols and the actual centroid grid.
\\subsection{Mamdani Inference and Defuzzification}
\\label{sec:inference}
For rule $r$, let $A_r$, $B_r$, and $C_r$ denote its temperature,
humidity, and command fuzzy sets. Their membership functions are
$\\mu_{A_r}$, $\\mu_{B_r}$, and $\\mu_{C_r}$, with dimensionless values
in $[0,1]$. Minimum implements AND and consequent clipping \\cite{zadeh1965,mamdani1975}:
\\begin{align}
\\alpha_r &= \\min\\{\\mu_{A_r}(T),\\mu_{B_r}(H)\\},\\label{eq:firing}\\\\
\\mu'_r(u) &= \\min\\{\\alpha_r,\\mu_{C_r}(u)\\}.\\label{eq:clipping}
\\end{align}
Here $\\alpha_r$ is the firing strength and $\\mu'_r$ is the clipped
consequent. Maximum aggregates the nine rules:
\\begin{equation}
\\mu_{\\mathrm{out}}(u)=\\max_{r\\in\\{1,\\ldots,9\\}}\\mu'_r(u).
\\label{eq:aggregation}
\\end{equation}
To calculate the crisp defuzzified command $u^*$, we discretize the continuous output universe $u \\in [0, 100]\\%$ onto a uniform discrete grid of $M = 11$ sample points with resolution $\\Delta u = 100 / (11 - 1) = 10\\%$:
\\begin{equation}
u_j \\in \\{0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100\\}\\%, \\quad j = 1, \\ldots, 11.
\\end{equation}
The discrete centroid defuzzification is evaluated as:
\\begin{equation}
u^*\\approx
\\frac{\\sum_{j=1}^{M}u_j\\mu_{\\mathrm{out}}(u_j)}
{\\sum_{j=1}^{M}\\mu_{\\mathrm{out}}(u_j)}.
\\label{eq:centroid}
\\end{equation}
Because the input membership functions cover $[0, 40]^\\circ\\text{C} \\times [0, 100]\\%$, at least one rule fires with $\\alpha_r > 0$ for any valid input pair $(T, H)$, guaranteeing that $\\sum_{j=1}^{M}\\mu_{\\mathrm{out}}(u_j) > 0$ strictly holds and prevents division by zero.

% Owner: Vo-Khang-Duy Pham, including the aggregated-output/centroid plot.
% Reviewer: Minh-Thuan Le checks consistency with membership functions/rules.
\\subsection{Complete Manual Inference Calculation}
\\label{sec:worked-example}
To illustrate the complete Mamdani inference procedure, consider the operating input pair $(T_0, H_0) = (20^\\circ\\text{C}, 60\\%)$ located in the overlapping transition regions for both temperature and humidity.

\\subsubsection{Fuzzification}
Evaluating the temperature memberships at $T_0 = 20^\\circ\\text{C}$:
\\begin{align*}
\\mu_{A_1}(20) &= \\frac{25 - 20}{25 - 15} = \\frac{5}{10} = 0.50,\\\\
\\mu_{A_2}(20) &= \\frac{20 - 15}{25 - 15} = \\frac{5}{10} = 0.50,\\\\
\\mu_{A_3}(20) &= 0.00.
\\end{align*}
Evaluating the relative humidity memberships at $H_0 = 60\\%$:
\\begin{align*}
\\mu_{B_1}(60) &= 0.00,\\\\
\\mu_{B_2}(60) &= \\frac{70 - 60}{70 - 50} = \\frac{10}{20} = 0.50,\\\\
\\mu_{B_3}(60) &= \\frac{60 - 50}{70 - 50} = \\frac{10}{20} = 0.50.
\\end{align*}

\\subsubsection{Rule Evaluation and Firing Strengths}
Substituting into \\eqref{eq:firing} across all nine rules:
\\begin{itemize}
\\item Rule 1 ($A_1 \\land B_1 \\to C_1$): $\\alpha_1 = \\min(0.50, 0.00) = 0.00$ (Inactive).
\\item Rule 2 ($A_1 \\land B_2 \\to C_1$): $\\alpha_2 = \\min(0.50, 0.50) = 0.50$ (\\textbf{Active}).
\\item Rule 3 ($A_1 \\land B_3 \\to C_2$): $\\alpha_3 = \\min(0.50, 0.50) = 0.50$ (\\textbf{Active}).
\\item Rule 4 ($A_2 \\land B_1 \\to C_1$): $\\alpha_4 = \\min(0.50, 0.00) = 0.00$ (Inactive).
\\item Rule 5 ($A_2 \\land B_2 \\to C_2$): $\\alpha_5 = \\min(0.50, 0.50) = 0.50$ (\\textbf{Active}).
\\item Rule 6 ($A_2 \\land B_3 \\to C_3$): $\\alpha_6 = \\min(0.50, 0.50) = 0.50$ (\\textbf{Active}).
\\item Rule 7 ($A_3 \\land B_1 \\to C_2$): $\\alpha_7 = \\min(0.00, 0.00) = 0.00$ (Inactive).
\\item Rule 8 ($A_3 \\land B_2 \\to C_3$): $\\alpha_8 = \\min(0.00, 0.50) = 0.00$ (Inactive).
\\item Rule 9 ($A_3 \\land B_3 \\to C_3$): $\\alpha_9 = \\min(0.00, 0.50) = 0.00$ (Inactive).
\\end{itemize}
Exactly four rules (Rules 2, 3, 5, and 6) fire with equal strength $\\alpha = 0.50$.

\\subsubsection{Consequent Clipping and Aggregation}
Applying \\eqref{eq:clipping}, the consequents are clipped at height $0.50$:
\\begin{align*}
\\mu'_{C_1}(u) &= \\min(0.50, \\mu_{C_1}(u)),\\\\
\\mu'_{C_2}(u) &= \\min(0.50, \\mu_{C_2}(u)),\\\\
\\mu'_{C_3}(u) &= \\min(0.50, \\mu_{C_3}(u)).
\\end{align*}
Aggregating via maximum \\eqref{eq:aggregation}, the combined envelope is:
\\begin{equation}
\\mu_{\\mathrm{out}}(u) = \\max\\{\\mu'_{C_1}(u), \\mu'_{C_2}(u), \\mu'_{C_3}(u)\\}.
\\end{equation}
Because the three sets $C_1, C_2, C_3$ form a partition of unity on $[0, 100]\\%$ and each is clipped at $0.50$, their union creates a uniform plateau of height $0.50$ across the entire grid:
\\begin{equation}
\\mu_{\\mathrm{out}}(u_j) = 0.50 \\quad \\text{for all } j = 1, \\ldots, 11.
\\end{equation}

\\subsubsection{Defuzzification}
Using \\eqref{eq:centroid} on the $M=11$ grid:
\\begin{align*}
\\sum_{j=1}^{11} \\mu_{\\mathrm{out}}(u_j) &= 11 \\times 0.50 = 5.50 > 0,\\\\
\\sum_{j=1}^{11} u_j \\mu_{\\mathrm{out}}(u_j) &= 0.50 \\times \\sum_{j=1}^{11} u_j = 0.50 \\times 550 = 275.00,\\\\
u^* &= \\frac{275.00}{5.50} = 50.00\\%.
\\end{align*}
The computed centroid command is $u^* = 50.00\\%$, indicating a perfectly balanced medium fan speed.

\\begin{figure}[htbp]
\\centering
\\includegraphics[width=\\linewidth]{fig2.png}
\\caption{Clipped consequents, aggregated envelope $\\mu_{\\mathrm{out}}(u)$, and discrete centroid $u^* = 50.00\\%$ for the worked example $(T=20^\\circ\\text{C}, H=60\\%)$.}
\\label{fig:aggregation}
\\end{figure}

Fig.~\\ref{fig:aggregation} demonstrates how Mamdani min-max inference smoothly balances multiple competing rules. When temperature is borderline between Cool and Warm, and humidity is borderline between Normal and Wet, the system activates Slow, Medium, and Fast consequents equally, producing an intermediate command.

% Owner: Vo-Khang-Duy Pham. Agree on baseline and five input pairs with Thuan.
\\subsection{Crisp-Threshold Baseline and Comparison Protocol}
\\label{sec:baseline}
To rigorously benchmark the fuzzy inference system, we specify a deterministic crisp baseline controller based on rigid thresholds:
\\begin{equation}
u_{\\mathrm{crisp}}(T, H) = 
\\begin{cases}
85\\%, & \\text{if } T \\ge 30^\\circ\\text{C} \\text{ or } (T \\ge 25^\\circ\\text{C} \\text{ and } H \\ge 70\\%),\\\\
50\\%, & \\text{else if } T \\ge 20^\\circ\\text{C},\\\\
15\\%, & \\text{otherwise}.
\\end{cases}
\\label{eq:crisp_baseline}
\\end{equation}
This baseline represents conventional stepped thermostat logic with complete coverage over $[0, 40]^\\circ\\text{C} \\times [0, 100]\\%$.

We evaluate both systems on five representative input pairs agreed upon with team members:
\\begin{enumerate}
\\item $(10^\\circ\\text{C}, 20\\%)$: Left boundary case (single rule active).
\\item $(20^\\circ\\text{C}, 60\\%)$: Transition overlap case (worked example, multiple rules).
\\item $(25^\\circ\\text{C}, 50\\%)$: Central core case at set peaks ($A_2$ and $B_2$).
\\item $(32^\\circ\\text{C}, 85\\%)$: High-temperature and high-humidity comfort boundary.
\\item $(40^\\circ\\text{C}, 100\\%)$: Extreme right boundary saturation.
\\end{enumerate}

% Owner: Vo-Khang-Duy Pham. Agree on one controlled change with Thuan.
\\subsection{Sensitivity-Study Protocol}
\\label{sec:sensitivity-method}
To investigate system sensitivity, we modify a single membership function parameter while keeping all other variables, rules, and defuzzification settings identical. The original upper temperature boundary $A_3$ (Hot) parameterized as $[25, 35, 40, 40]^\\circ\\text{C}$ is adjusted to:
\\begin{equation}
A_3^{\\mathrm{mod}} = [20, 30, 40, 40]^\\circ\\text{C}.
\\end{equation}
This shift leftward simulates a heightened thermal sensitivity where the fan controller initiates high-speed cooling at lower ambient temperatures. All calculations are executed with double verification via manual calculation and automated script.

\\section{Results and Discussion}
\\label{sec:results}
% Owner: Vo-Khang-Duy Pham, including all values in the comparison table.
\\subsection{Five-Case Baseline Comparison}
\\label{sec:baseline-comparison}
Table~\\ref{tab:comparison} presents the comparative evaluation of the deterministic crisp controller, the proposed fuzzy logic system, and the modified fuzzy model across the five designated test scenarios.

\\begin{table}[htbp]
\\caption{Five-Case Comparison of Crisp, Fuzzy, and Modified Models}
\\label{tab:comparison}
\\centering
\\begin{tabular}{cccccc}
\\hline
\\textbf{Case} & \\textbf{$T$ ($^\\circ$C)} & \\textbf{$H$ (\\%)} & \\textbf{Crisp (\\%)} & \\textbf{Fuzzy (\\%)} & \\textbf{Modified (\\%)} \\\\
\\hline
1 & 10 & 20  & 15.00 & 17.78 & 17.78 \\\\
2 & 20 & 60  & 50.00 & 50.00 & 50.00 \\\\
3 & 25 & 50  & 50.00 & 50.00 & 67.50 \\\\
4 & 32 & 85  & 85.00 & 81.21 & 82.22 \\\\
5 & 40 & 100 & 85.00 & 82.22 & 82.22 \\\\
\\hline
\\end{tabular}
\\end{table}

The results highlight key behavioral distinctions between crisp and fuzzy control:
\\begin{itemize}
\\item In Case 1 $(10^\\circ\\text{C}, 20\\%)$, only Rule 1 fires ($\\mu_{A_1}=1, \\mu_{B_1}=1 \\implies C_1$). The fuzzy centroid yields $17.78\\%$ due to the trapezoidal shape of $C_1$, which smoothly ramps down rather than clamping to an arbitrary $15.00\\%$.
\\item In Case 2 $(20^\\circ\\text{C}, 60\\%)$ and Case 3 $(25^\\circ\\text{C}, 50\\%)$, both crisp and fuzzy systems yield exactly $50.00\\%$, demonstrating that the fuzzy rule base aligns with expected median comfort requirements.
\\item In Cases 4 and 5, the crisp controller jumps discontinuously to $85.00\\%$, whereas the fuzzy system produces $81.21\\%$ and $82.22\\%$, reflecting the centroid of the trapezoid $C_3$ on the discrete grid. Most importantly, fuzzy control avoids abrupt step changes around thresholds.
\\end{itemize}

% Owner: Vo-Khang-Duy Pham. Supply numerical findings to Thuan for IV-C.
\\subsection{Effect of the Rule or Membership Change}
\\label{sec:sensitivity-results}
The sensitivity experiment adjusting $A_3$ to $[20, 30, 40, 40]^\\circ\\text{C}$ reveals the following:
\\begin{itemize}
\\item \\textbf{Cases 1, 2, and 5 exhibit zero change ($0.00$ percentage points):} In Case 1 ($T=10^\\circ\\text{C}$), $T$ remains well below the altered support ($20^\\circ\\text{C}$). In Case 2 ($T=20^\\circ\\text{C}$), $\\mu_{A_3^{\\mathrm{mod}}}(20) = 0.00$, leaving inference identical. In Case 5 ($T=40^\\circ\\text{C}$), the temperature was already saturated at $\\mu_{A_3}=1.00$.
\\item \\textbf{Case 3 $(25^\\circ\\text{C}, 50\\%)$ shows a significant change of $+17.50$ percentage points:} Originally, at $T=25^\\circ\\text{C}$, $\\mu_{A_3}=0.00$, yielding $u^* = 50.00\\%$. Under the modified model, $\\mu_{A_3^{\\mathrm{mod}}}(25) = (25-20)/(30-20) = 0.50$. Consequently, Rule 8 ($A_3 \\land B_2 \\to C_3$) activates with $\\alpha_8 = \\min(0.50, 1.00) = 0.50$. The clipping of $C_3$ (Fast) pulls the centroid from $50.00\\%$ up to $67.50\\%$.
\\item \\textbf{Case 4 $(32^\\circ\\text{C}, 85\\%)$ shows a minor increase of $+1.01$ percentage points:} Here, $\\mu_{A_3}$ rises from $0.70$ to $1.00$, slightly strengthening the clipping of $C_3$ and elevating the centroid from $81.21\\%$ to $82.22\\%$.
\\end{itemize}
This quantitative comparison confirms that boundary tuning selectively adjusts transition sensitivities without perturbing non-target operational regimes.

"""

# Next, IV-D Limitations
limitations_marker = """% Owner: Vo-Khang-Duy Pham.
\\subsection{Limitations and Applicability}
\\assignment{Vo-Khang-Duy Pham.}
\\placeholder{Discuss subjective membership and rule choices, the small
five-case evaluation, and absence of a physical plant model or feedback.
Explain why a static command mapping alone cannot establish energy
savings or closed-loop stability. Identify evidence required for those
claims and avoid interpreting command percentage as measured power.}"""

if limitations_marker not in text:
    limitations_marker = limitations_marker.replace('\n', '\r\n')

assert limitations_marker in text, "limitations_marker not found"

limitations_replacement = """% Owner: Vo-Khang-Duy Pham.
\\subsection{Limitations and Applicability}
\\label{sec:limitations}
While fuzzy logic provides continuous and intuitive mapping, several fundamental limitations must be acknowledged:
\\begin{enumerate}
\\item \\textbf{Subjectivity in Membership and Rule Design:} The partition boundaries and rule matrices are designed heuristically based on qualitative comfort perceptions. Different designers could select different breakpoints, resulting in slightly divergent command outputs.
\\item \\textbf{Absence of Physical Plant Dynamics and Closed-Loop Feedback:} The proposed model is an open-loop static recommender mapping $(T, H) \\mapsto u$. It does not model thermal inertia, room volume, air flow dynamics, or heat sources.
\\item \\textbf{No Direct Energy Savings Guarantee:} Command percentage cannot be conflated with electrical power consumption or energy savings. Without dynamic closed-loop integration with a physical room and sensor feedback, claims regarding energy efficiency or closed-loop Lyapunov stability cannot be substantiated.
\\item \\textbf{Discretization Sensitivity:} Centroid defuzzification approximated via $M=11$ points introduces slight discretization bias at the extreme boundaries (e.g., yielding $82.22\\%$ instead of $85\\%$--$90\\%$ for extreme inputs).
\\end{enumerate}"""

# Slice replacement for part 1
idx_start = text.find(start_marker)
idx_end1 = text.find(end_marker_1)

new_text = text[:idx_start] + part1_replacement + text[idx_end1:]
new_text = new_text.replace(limitations_marker, limitations_replacement)

with open('src/main.tex', 'w', encoding='utf-8') as f:
    f.write(new_text)

print("Updated src/main.tex successfully!")
