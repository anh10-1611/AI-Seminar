# SOLO PRESENTATION SCRIPT (CS420 - TOPIC S10)
**Topic:** Fuzzy Logic and Mamdani Inference: Making Decisions with Linguistic Rules  
**Application:** Smart Fan Speed Control System  
**Presenter:** Bao-Minh-Triet Nguyen (Student ID: **24125047**)  
**Team Members:** Bao-Minh-Triet Nguyen, Minh-Thuan Le, Vo-Khang-Duy Pham  
**Total Target Time:** ~13–14 minutes presentation + ~5 minutes Q&A  

---

## PRESENTATION OVERVIEW & PACING
* **Part 1: Motivation & Theoretical Foundations (Slides 1–3):** ~3.0 minutes
* **Part 2: Model Design & Architecture (Slides 4–6):** ~3.5 minutes
* **Part 3: Worked Example & Experimental Analysis (Slides 7–10):** ~4.5 minutes
* **Part 4: Strengths, Limitations & Conclusion (Slides 11–14):** ~3.0 minutes

---

## DETAILED SLIDE-BY-SLIDE SCRIPT (SPOKEN ENGLISH)

### Slide 1: Title
* **Estimated Duration:** ~30 seconds
* **Speech:**
  > "Good morning, Professor and classmates. 
  > My name is Bao-Minh-Triet Nguyen, and today I am presenting on behalf of our team—including Minh-Thuan Le, Vo-Khang-Duy Pham, and myself—on CS420 Seminar Topic S10: *'Fuzzy Logic and Mamdani Inference: Making Decisions with Linguistic Rules'*.
  > In this talk, I will walk you through both the mathematical theory and an engineering demonstration: an intelligent fan speed controller that translates qualitative human words into precise, smooth control actions."

---

### Slide 2: Motivation & The Guiding Question
* **Estimated Duration:** ~1 minute 15 seconds
* **Speech:**
  > "Let us start with our central guiding question: 
  > *'How can a qualitative statement like `temperature is high` determine a precise fan speed?'*
  > 
  > In traditional Boolean logic, things are strictly black and white—either 0 or 1, ON or OFF. 
  > For example, imagine a crisp thermostat rule: *'Turn the fan ON if temperature is at least 30 degrees Celsius.'* If the room temperature hovers right around 29.9 and 30.0 degrees, the switch chatters rapidly back and forth between ON and OFF. This causes loud noise and quickly wears out the motor hardware.
  > 
  > In contrast, the real world is gradual. People do not feel heat like a digital switch—we say words like *'it feels warm'* or *'it is humid'*. 
  > Fuzzy logic allows computers to understand these human linguistic nuances, delivering smooth, continuous speed transitions that naturally dampen small sensor fluctuations."

---

### Slide 3: Foundations: Literature & Key Distinction
* **Estimated Duration:** ~1 minute 15 seconds
* **Speech:**
  > "Our project builds upon two landmark milestones in artificial intelligence:
  > 
  > First, in 1965, Professor Lotfi Zadeh introduced Fuzzy Set Theory. He generalized binary logic into continuous membership degrees $\mu$, taking values anywhere from 0 to 1.
  > 
  > Ten years later, in 1975, Mamdani and Assilian showed that fuzzy rules could control a dynamic physical plant—specifically a steam engine—by translating human boiler-operator heuristics into min-max logic. In our seminar, we adapt Mamdani's framework to build a static fan-speed recommender.
  > 
  > An essential theoretical point that is often misunderstood: **Fuzzy Membership is NOT Probability**:
  > - *Membership grade* represents the degree of belonging to a vague concept. When we say $\mu_{\text{Warm}}(20^\circ\text{C}) = 0.5$, it means 20 degrees is partially warm and partially cool.
  > - In contrast, *Probability* describes the likelihood of an uncertain random event, such as a 50% chance of rain tomorrow. Here, there is no randomness—only linguistic vagueness."

---

### Slide 4: System Variables & Membership Functions
* **Estimated Duration:** ~1 minute 15 seconds
* **Speech:**
  > "Now, let us examine our system variables and membership functions.
  > 
  > We define a two-input, one-output system:
  > - **Input 1 - Temperature ($T$):** Spanning 0 to 40 degrees Celsius, partitioned into *Cool ($A_1$)*, *Warm ($A_2$)*, and *Hot ($A_3$)*.
  > - **Input 2 - Relative Humidity ($H$):** Spanning 0 to 100%, partitioned into *Dry ($B_1$)*, *Normal ($B_2$)*, and *Wet ($B_3$)*.
  > - **Output - Fan Speed Command ($u$):** Spanning 0 to 100%, partitioned into *Slow ($C_1$)*, *Medium ($C_2$)*, and *Fast ($C_3$)*.
  > 
  > Looking at the graphs on the right:
  > We choose trapezoidal shoulder functions at the outer boundaries so that extreme readings—such as below 15 degrees or above 35 degrees—saturate reliably at 1.0. 
  > In the central region, we use symmetric triangular functions to provide smooth, linear interpolation."

---

### Slide 5: The $3 \times 3$ Linguistic Rule Matrix
* **Estimated Duration:** ~1 minute 15 seconds
* **Speech:**
  > "Next is our rule base. Because we have three sets for Temperature and three for Humidity, the Cartesian product gives a complete $3 \times 3$ matrix of nine rules.
  > 
  > Our rule base was designed according to three fundamental engineering principles:
  > 1. **Monotonicity:** As temperature or humidity increases, the fan speed never decreases.
  > 2. **Full Coverage:** Every valid coordinate in the input space triggers at least one rule with positive membership ($\sum \mu > 0$). This guarantees the system never encounters an undefined state or a division-by-zero error.
  > 3. **Physical Comfort:** Consider Rule 6: IF Temperature is Warm AND Humidity is Wet, THEN Fan Speed is Fast. High humidity prevents sweat from evaporating, making a room feel stuffy even before the thermometer hits 'Hot'. The rule actively addresses human thermal comfort."

---

### Slide 6: Mamdani Inference: 4-Step Pipeline
* **Estimated Duration:** ~1 minute
* **Speech:**
  > "How does the system compute an actual fan speed from these inputs and rules? 
  > The Mamdani pipeline runs in four deterministic mathematical steps:
  > 
  > 1. **Fuzzification:** We evaluate the raw sensor values on our membership curves to find membership grades $\mu_A(T)$ and $\mu_B(H)$.
  > 2. **Rule Firing Strength:** For each rule, the antecedent connects conditions with `AND`. In fuzzy logic, `AND` is evaluated using the minimum operator: $\alpha_r = \min(\mu_{A_r}(T), \mu_{B_r}(H))$.
  > 3. **Clipping & Aggregation:** Each consequence set is clipped at height $\alpha_r$. We then combine all active clipped sets using the maximum operator (`OR`), forming an overall envelope $\mu_{\text{out}}(u)$.
  > 4. **Discrete Centroid Defuzzification:** Finally, to drive physical hardware, we compute the center of gravity over a uniform 11-point grid, ranging from 0% to 100% in steps of 10%."

---

### Slide 7: Worked Example: Case 2 ($T = 20^\circ\text{C}, H = 60\%$)
* **Estimated Duration:** ~1 minute 15 seconds
* **Speech:**
  > "To verify the math by hand, let us trace an exact numerical worked example: Case 2, where Temperature is 20 degrees Celsius and Humidity is 60%.
  > 
  > - **In Step 1 (Fuzzification):**
  >   - At 20 degrees, the temperature lies exactly halfway between Cool and Warm: $\mu_{\text{Cool}}(20) = 0.50$ and $\mu_{\text{Warm}}(20) = 0.50$, while Hot is 0.
  >   - At 60% humidity, it lies halfway between Normal and Wet: $\mu_{\text{Normal}}(60) = 0.50$ and $\mu_{\text{Wet}}(60) = 0.50$, while Dry is 0.
  > 
  > - **In Step 2 (Rule Evaluation):**
  >   Out of nine rules, exactly four fire with non-zero strength ($\alpha = 0.50$):
  >   - Rule 2 (Cool + Normal) triggers Slow ($C_1$) at $\alpha_2 = 0.50$.
  >   - Rule 3 (Cool + Wet) triggers Medium ($C_2$) at $\alpha_3 = 0.50$.
  >   - Rule 5 (Warm + Normal) triggers Medium ($C_2$) at $\alpha_5 = 0.50$.
  >   - Rule 6 (Warm + Wet) triggers Fast ($C_3$) at $\alpha_6 = 0.50$.
  > 
  > As a result, Slow, Medium, and Fast are all clipped at height 0.50."

---

### Slide 8: Worked Example: Aggregation & Centroid
* **Estimated Duration:** ~1 minute 15 seconds
* **Speech:**
  > "Please look at the plot on the left.
  > Because all three output sets are clipped at height 0.50 and their bases overlap across the entire output range $[0, 100]\%$, their maximum union forms a completely flat horizontal line at height 0.50.
  > 
  > Now, let us calculate the discrete centroid over our 11 sample points ($0, 10, 20, \dots, 100\%$):
  > - The numerator is the weighted sum: $0.50 \times (0 + 10 + \dots + 100) = 0.50 \times 550 = 275.00$.
  > - The denominator is the sum of heights: $11 \times 0.50 = 5.50$, which is strictly positive.
  > - Dividing 275.00 by 5.50 gives exactly **$50.00\%$**.
  > 
  > This confirms the balanced mathematical symmetry of our design under midpoint conditions."

---

### Slide 9: Comparison: Fuzzy vs. Crisp Baseline
* **Estimated Duration:** ~1 minute 15 seconds
* **Speech:**
  > "We tested our model across five representative boundary and intermediate scenarios and compared them with a multilinear crisp baseline.
  > 
  > From the results in the table, three key insights emerge:
  > 1. **Smooth Boundary Inertia:** At extreme conditions—Case 1 (Cold/Dry) and Case 5 (Hot/Wet)—the crisp baseline clamps strictly to 15% and 85%. The fuzzy recommender outputs 17.78% and 82.22%, preventing abrupt saturation at the borders.
  > 2. **Agreement in the Center:** Under balanced conditions—Case 2 and Case 3—both models agree on an intuitive 50.00% fan speed.
  > 3. **Elimination of Steps:** Unlike crisp logic, fuzzy inference ensures continuous, smooth transitions across all intermediate operating points."

---

### Slide 10: Sensitivity Analysis: Shifting 'Hot' ($A_3^{\text{mod}}$)
* **Estimated Duration:** ~1 minute 15 seconds
* **Speech:**
  > "Next, we investigated parameter sensitivity: what happens if we adjust a membership function?
  > We lowered the threshold for 'Hot' ($A_3$) by $5^\circ\text{C}$—shifting its support from $[25, 35, 40, 40]$ to $[20, 30, 40, 40]$.
  > 
  > The impact is striking:
  > - In Case 3 ($25^\circ\text{C}, 50\%$ humidity), originally $\mu_{\text{Hot}}(25) = 0$, so only Medium speed fired ($u^* = 50.00\%$).
  > - With the shifted boundary, $\mu_{\text{Hot}}^{\text{mod}}(25)$ becomes $0.50$. Rule 8 activates Fast speed at strength 0.50, pulling the centroid up from **$50.00\%$ to $67.50\%$—a surge of $+17.50\%$**!
  > - Meanwhile, Cases 1, 2, and 5 show $0.00\%$ change because their inputs remain outside the shifted support.
  > 
  > This proves that control engineers can tune the responsiveness of the system simply by adjusting membership slopes, without altering rule logic."

---

### Slide 11: Strengths of the Fuzzy Recommender
* **Estimated Duration:** ~1 minute
* **Speech:**
  > "Here, we summarize the four major strengths of our Mamdani fuzzy system:
  > 1. **Intuitive & Explainable (White-Box):** Unlike black-box neural networks, our system is governed by transparent IF-THEN rules that domain engineers can inspect, audit, and modify directly without complex mathematics.
  > 2. **Smooth Actuator Response:** By replacing sharp binary switching with continuous output commands, it eliminates chattering, reduces wear on motor hardware, and provides stable thermal comfort.
  > 3. **High Design Tunability:** As we saw in the sensitivity study, shifting membership slopes allows designers to recalibrate sensitivity without rewriting the underlying rule base.
  > 4. **Fast Embedded Computation:** Evaluating an 11-point discrete centroid requires only basic multiplications and one division, executing in microseconds on low-cost microcontrollers."

---

### Slide 12: Critical Limitations & Scope Boundary
* **Estimated Duration:** ~1 minute 15 seconds
* **Speech:**
  > "Equally important, rigorous scientific engineering requires us to state what this model **can and cannot claim**:
  > 1. **Static Open-Loop Mapping:** Our system evaluates instantaneous $(T, H)$ pairs. It does not model heat sources, room volume, thermal inertia, or how air circulates over time.
  > 2. **No Energy Savings Can Be Claimed:** A lower fan percentage command does not prove real electrical energy reduction without actual fan motor power curves ($P \propto \omega^3$) and dynamic run-time integration.
  > 3. **No Closed-Loop Stability Proof:** True control stability requires feedback differential equations tracking error $e$ and rate of change $\Delta e$.
  > 4. **Grid Approximation Effect:** Using an 11-point uniform grid introduces minor deviations—up to 2.88 percentage points in Case 4—compared to dense continuous calculus integration ($M=1001$)."

---

### Slide 13: Conclusion & Answer to Guiding Question
* **Estimated Duration:** ~45 seconds
* **Speech:**
  > "In conclusion, we return to our opening guiding question: *'How can `temperature is high` determine fan speed?'*
  > 
  > The answer is through a transparent four-step numerical pipeline: fuzzification maps physical sensors to continuous degrees of truth; rule evaluation computes linguistic logic; maximum aggregation combines active fuzzy sets; and discrete centroid defuzzification yields a deterministic speed command.
  > 
  > Fuzzy inference successfully bridges subjective human language and physical actuation, provided that engineers explicitly document and validate their membership parameters."

---

### Slide 14: Thank You & Q&A
* **Estimated Duration:** ~15 seconds
* **Speech:**
  > "That concludes my presentation on behalf of Triet, Thuan, and Duy. 
  > Thank you very much, Professor and classmates, for your attention. 
  > I am now ready and very glad to answer any questions you may have!"

---

## DEFENSE Q&A PREPARATION (FOR TRIET)

Here are the three most critical questions that professors or classmates are likely to ask, along with clear, well-structured sample answers:

### Question 1: *Why did you choose an 11-point discrete grid ($M=11$) instead of continuous calculus integration for defuzzification?*
* **Answer (Triet):**
  > "Continuous integration of an irregular polygon formed by clipped overlapping sets requires subdividing the universe into multiple piecewise intervals and integrating polynomials, which is computationally expensive for embedded microcontrollers. 
  > An 11-point uniform grid (with a 10% step size) requires only 11 multiplications and one division, executing in fractions of a millisecond. In our report, we benchmarked this against a dense 1001-point grid: the maximum deviation across all cases is less than 2.88 percentage points, which is well within acceptable engineering tolerances for a fan actuator."

### Question 2: *How does this fuzzy system handle sensor noise or momentary measurement spikes compared to crisp logic?*
* **Answer (Triet):**
  > "In crisp threshold logic, sensor noise fluctuating around a boundary—such as $29.9^\circ\text{C}$ to $30.0^\circ\text{C}$—causes rapid, full-scale ON/OFF switching (chattering).
  > In our fuzzy model, triangular and trapezoidal membership functions have bounded, continuous slopes. A minor 0.1-degree fluctuation causes only a minor change in membership grade (less than 0.01), which translates into a tiny, continuous adjustment in output command. The overlapping membership functions act as a natural low-pass filter, dampening high-frequency sensor noise."

### Question 3: *Why does your report emphasize that this static fuzzy mapping cannot prove energy savings or closed-loop stability?*
* **Answer (Triet):**
  > "That is an essential systems engineering distinction. Our model is a static open-loop mapping: given $(T, H)$ right now, it outputs speed $u$. It does not model room thermodynamics, room volume, thermal dissipation, or how the fan speed alters future temperature.
  > Proving closed-loop stability requires dynamic state equations with feedback—tracking error $e = T - T_{\text{target}}$ and change in error $\Delta e$. Furthermore, fan electrical power scales cubically with rotational speed ($P \propto \omega^3$). Without dynamic closed-loop simulations and actual wattage measurements over time, claiming energy savings or stability would be scientifically unjustified."
