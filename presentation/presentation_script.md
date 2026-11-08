# SEMINAR PRESENTATION SCRIPT (CS420 - TOPIC S10)
**Topic:** Fuzzy Logic and Mamdani Inference: Making Decisions with Linguistic Rules  
**Application:** Smart Fan Speed Control System  
**Authors / Presenters:**
- Bao-Minh-Triet Nguyen (Student ID: **24125047**)
- Minh-Thuan Le (Student ID: **24125105**)
- Vo-Khang-Duy Pham (Student ID: **24125098**)

---

## Suggested Role Distribution
- **Triet (Introduction & Conclusion):** Slides 1, 2, 3, 10, 11
- **Thuan (Theoretical Foundations & Modeling):** Slides 4, 5, 6
- **Duy (Step-by-Step Worked Example & Sensitivity/Empirical Analysis):** Slides 7, 8, 9

---

## DETAILED SLIDE-BY-SLIDE SCRIPT

### Slide 1: Title Page
- **Presenter:** Triet
- **Estimated Duration:** ~30 seconds
- **Speech:**
  > "Good morning/afternoon, Professor and fellow classmates! Welcome to our seminar presentation for Topic S10 in CS420: *'Fuzzy Logic and Mamdani Inference: Making Decisions with Linguistic Rules'*. Our team consists of three members: Bao-Minh-Triet Nguyen, Minh-Thuan Le, and Vo-Khang-Duy Pham. In this talk, we present both the theoretical principles and a practical engineering implementation: an automated, intelligent fan speed control system governed by environmental temperature and relative humidity."

---

### Slide 2: Agenda
- **Presenter:** Triet
- **Estimated Duration:** ~30 seconds
- **Speech:**
  > "Our presentation is organized into five core sections:
  > 1. Motivation and problem formulation: Why do we need fuzzy logic over traditional boolean logic?
  > 2. Theoretical foundations of Mamdani fuzzy inference systems.
  > 3. A complete, step-by-step worked example tracing an input state through fuzzification, aggregation, and defuzzification.
  > 4. Comparative evaluation against a multilinear crisp baseline and a parametric sensitivity analysis.
  > 5. Key takeaways, conclusions, and open Q&A."

---

### Slide 3: Motivation: Why Fuzzy Logic?
- **Presenter:** Triet
- **Estimated Duration:** ~1 minute 15 seconds
- **Speech:**
  > "Let us begin with the core motivation: why should we prefer fuzzy logic over classical crisp logic?
  > In classical boolean logic, boundaries are sharp and rigid—statements are strictly True or False, 1 or 0. Suppose we establish a rule: 'Turn the fan to 100% if temperature is at least 30 degrees Celsius, otherwise turn it off.' If the room temperature hovers around 29.9 and 30.0 degrees, the actuator oscillates violently between on and off. This phenomenon—known as chattering—degrades motor hardware, consumes excessive energy, and causes acoustic discomfort.
  > In 1965, Professor Lotfi Zadeh introduced fuzzy set theory, which generalizes characteristic functions to continuous membership degrees between 0 and 1. Humans reason naturally in qualitative terms: 'it feels warm', 'it is moderately humid'. Fuzzy logic enables computers to process these linguistic nuances, providing smooth, continuous, and robust control without requiring complex differential equations."

---

### Slide 4: System Architecture & State Space
- **Presenter:** Thuan
- **Estimated Duration:** ~1 minute 30 seconds
- **Speech:**
  > "Thank you, Triet. I will now walk through the system architecture and state space design.
  > Our fuzzy inference system takes two physical sensor inputs and yields one actuation command:
  > - **Input 1 - Temperature ($T$):** Spanning $[0, 40]^\circ\text{C}$, partitioned into three linguistic terms: *Cool ($A_1$)*, *Warm ($A_2$)*, and *Hot ($A_3$)*.
  > - **Input 2 - Relative Humidity ($H$):** Spanning $[0, 100]\%$, partitioned into *Dry ($B_1$)*, *Normal ($B_2$)*, and *Wet ($B_3$)*.
  > - **Output - Fan Speed ($u$):** Spanning $[0, 100]\%$, partitioned into *Slow ($C_1$)*, *Medium ($C_2$)*, and *Fast ($C_3$)*.
  > 
  > As illustrated in the figure, we adopt trapezoidal membership functions at the left and right boundaries to guarantee full saturation at extreme ambient conditions, and symmetric triangular functions in the central core region to produce smooth, linear interpolations."

---

### Slide 5: Theoretical Foundations of Mamdani Inference
- **Presenter:** Thuan
- **Estimated Duration:** ~1 minute 45 seconds
- **Speech:**
  > "The computational pipeline of Mamdani inference proceeds through four deterministic mathematical steps:
  > 1. **Fuzzification:** We evaluate the membership degree of crisp sensor readings against the defined fuzzy sets, yielding $\mu_{A_r}(T)$ and $\mu_{B_r}(H) \in [0, 1]$.
  > 2. **Rule Firing Strength (Conjunction via Minimum):** For each rule $r$, the linguistic antecedent connects conditions with `AND`. In fuzzy set theory, this translates to the standard t-norm minimum operator: $\alpha_r = \min(\mu_{A_r}(T), \mu_{B_r}(H))$.
  > 3. **Consequent Clipping and Aggregation:** Each consequence set $\mu_{C_r}(u)$ is truncated at its firing strength $\alpha_r$. We then combine all nine clipped outputs using the s-norm maximum operator (disjunction `OR`), yielding a single aggregated polygon envelope $\mu_{\mathrm{out}}(u) = \max_r \mu'_{C_r}(u)$.
  > 4. **Discrete Centroid Defuzzification:** To drive physical hardware, we compute the center of gravity over a uniform discrete grid of $M=11$ points, ranging from 0% to 100% in steps of 10%."

---

### Slide 6: Linguistic Rule Base ($3 \times 3$ Matrix)
- **Presenter:** Thuan
- **Estimated Duration:** ~1 minute 15 seconds
- **Speech:**
  > "Here we show our $3 \times 3$ linguistic rule matrix, containing nine structured rules.
  > This rule base was crafted to guarantee three critical systems engineering criteria:
  > - **Monotonicity:** As temperature or humidity increases, the recommended fan speed never decreases.
  > - **Completeness:** Every possible coordinate in the input Cartesian space activates at least one rule with a positive firing degree, avoiding zero-denominator errors in defuzzification.
  > - **Psychrometric Human Comfort:** For example, Rule 6 specifies: IF Temperature is Warm AND Humidity is Wet, THEN Fan Speed is Fast. High humidity impedes human sweat evaporation, creating thermal discomfort even before ambient temperature reaches the 'Hot' threshold. The rule base actively counteracts this."

---

### Slide 7: Step-by-Step Worked Example ($T = 20^\circ\text{C}, H = 60\%$)
- **Presenter:** Duy
- **Estimated Duration:** ~2 minutes
- **Speech:**
  > "Thank you, Thuan. Next, I will demonstrate the exact numerical execution using our worked example: Case 2, where $T = 20^\circ\text{C}$ and $H = 60\%$.
  > - **Step 1 - Fuzzification:**
  >   + At $20^\circ\text{C}$, the point lies precisely at the midpoint between Cool and Warm: $\mu_{\text{Cool}}(20) = 0.50$ and $\mu_{\text{Warm}}(20) = 0.50$, while Hot is $0.00$.
  >   + At $60\%$, humidity falls right on the intersection between Normal and Wet: $\mu_{\text{Normal}}(60) = 0.50$ and $\mu_{\text{Wet}}(60) = 0.50$, while Dry is $0.00$.
  > - **Step 2 - Rule Evaluation:**
  >   Only four rules out of nine produce a non-zero activation:
  >   + Rule 2 (Cool $\wedge$ Normal $\rightarrow$ Slow): $\alpha_2 = \min(0.5, 0.5) = 0.50$.
  >   + Rule 3 (Cool $\wedge$ Wet $\rightarrow$ Medium): $\alpha_3 = \min(0.5, 0.5) = 0.50$.
  >   + Rule 5 (Warm $\wedge$ Normal $\rightarrow$ Medium): $\alpha_5 = \min(0.5, 0.5) = 0.50$.
  >   + Rule 6 (Warm $\wedge$ Wet $\rightarrow$ Fast): $\alpha_6 = \min(0.5, 0.5) = 0.50$.
  >   All other five rules evaluate to zero."

---

### Slide 8: Aggregation and Centroid Defuzzification
- **Presenter:** Duy
- **Estimated Duration:** ~1 minute 30 seconds
- **Speech:**
  > "Now, look at the figure on this slide. 
  > Because the activated rules cover Slow, Medium, and Fast, and each set is clipped at height 0.50, their union spans the entire output universe $[0, 100]\%$.
  > Consequently, the aggregated envelope $\mu_{\mathrm{out}}(u)$ forms a perfectly flat horizontal profile at height $0.50$ across all 11 evaluation points.
  > When we evaluate the discrete centroid formula:
  > - The numerator is the weighted sum: $\sum u_i \cdot 0.50 = 0.50 \times 550 = 275.00$.
  > - The denominator is the total sum of heights: $11 \times 0.50 = 5.50$.
  > - Dividing the two yields $u^* = 275.00 / 5.50 = \mathbf{50.00\%}$.
  > This confirms the perfect mathematical symmetry of our membership functions and rule weights under balanced input conditions."

---

### Slide 9: Comparative Evaluation & Sensitivity Analysis
- **Presenter:** Duy
- **Estimated Duration:** ~2 minutes
- **Speech:**
  > "We tested our model across five representative boundary and intermediate scenarios and compared them with a multilinear crisp baseline.
  > Two major findings emerge:
  > First, near the extreme margins (Case 1: cold/dry, Case 5: hot/wet), the crisp baseline clamps strictly to 15% and 85%, whereas the fuzzy system produces smooth saturation values of 17.78% and 82.22%, preventing harsh boundary discontinuities.
  > Second, we performed a **Parametric Sensitivity Test**: we shifted the lower bound of the 'Hot' membership set ($A_3$) down by $5^\circ\text{C}$—from $25^\circ\text{C}$ to $20^\circ\text{C}$ ($A_3^{\text{mod}}$).
  > In Case 3 ($25^\circ\text{C}, 50\%$), previously only the Medium set fired ($u^* = 50.00\%$). With the shifted threshold, Rule 8 triggers Fast at $\alpha=0.50$, surging the fan speed to **67.50%**—a net increase of $+17.50\%$.
  > This proves that tuning fuzzy set slopes allows control engineers to deliberately emphasize energy savings or user comfort without altering any rule logic."

---

### Slide 10: Summary and Strengths of Fuzzy Logic
- **Presenter:** Triet
- **Estimated Duration:** ~1 minute 15 seconds
- **Speech:**
  > "To synthesize our findings, the Mamdani Fuzzy Inference System demonstrates four definitive advantages:
  > 1. **High Linguistic Interpretability:** Complex multi-variable control laws are encapsulated in transparent, plain-language IF-THEN rules that domain experts can audit without solving non-linear differential equations.
  > 2. **Smooth, Continuous Actuation:** By replacing sharp crisp switches with gradual continuous transitions, it eliminates relay wear and tear while maximizing thermal comfort.
  > 3. **Modular Tunability:** Designers can re-target sensitivity simply by tweaking geometric coordinates of membership functions.
  > 4. **Embedded Computational Feasibility:** Using an 11-point uniform grid, the centroid calculation executes deterministically in fractions of a millisecond, making it ideal for low-cost microcontrollers such as ARM Cortex-M or ESP32."

---

### Slide 11: Conclusion & Q&A
- **Presenter:** All Team Members
- **Estimated Duration:** Dedicated for Q&A
- **Speech:**
  > "That concludes our presentation. On behalf of Triet, Thuan, and Duy, we would like to express our gratitude to Professor and our classmates for your kind attention. We now welcome any questions or discussion points you may have!"

---

## ANTICIPATED DEFENSE QUESTIONS & SAMPLE ANSWERS

1. **Question:** *Why did you select an 11-point discrete grid ($M=11$) instead of continuous calculus integration for defuzzification?*
   - **Answer (Duy):** Continuous integration of an irregular polygon formed by clipped overlapping sets requires subdividing the universe into numerous piecewise intervals and integrating polynomials, which is computationally expensive for microcontrollers. An 11-point grid ($10\%$ step size) yields a precision error of less than $0.5\%$ while requiring only 11 multiplications and one division, guaranteeing real-time execution.

2. **Question:** *How does the fuzzy system handle sensor noise or unexpected outliers?*
   - **Answer (Thuan):** Because triangular and trapezoidal membership functions have continuous, bounded linear slopes, small fluctuations caused by sensor noise induce only proportional, continuous changes in firing strengths. Unlike crisp thresholds—where noise around $30^\circ\text{C}$ causes rapid toggling—the fuzzy output dampens high-frequency noise naturally.
