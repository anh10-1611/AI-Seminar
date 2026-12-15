import numpy as np
import matplotlib.pyplot as plt

# Define membership functions
def mu_trap(x, a, b, c, d):
    x = np.asarray(x, dtype=float)
    y = np.zeros_like(x)
    for i, val in enumerate(x):
        if a == b and val <= b:
            y[i] = 1.0 if val <= c else max(0.0, (d - val) / (d - c))
        elif c == d and val >= c:
            y[i] = 1.0 if val >= b else max(0.0, (val - a) / (b - a))
        else:
            if val < a or val > d:
                y[i] = 0.0
            elif a <= val < b:
                y[i] = (val - a) / (b - a) if b > a else 1.0
            elif b <= val <= c:
                y[i] = 1.0
            elif c < val <= d:
                y[i] = (d - val) / (d - c) if d > c else 1.0
    return y if y.ndim > 0 else float(y)

def mu_tri(x, a, b, c):
    x = np.asarray(x, dtype=float)
    y = np.zeros_like(x)
    for i, val in enumerate(x):
        if val <= a or val >= c:
            y[i] = 0.0
        elif a < val <= b:
            y[i] = (val - a) / (b - a)
        elif b < val < c:
            y[i] = (c - val) / (c - b)
    return y if y.ndim > 0 else float(y)

# Variable definitions
# T: [0, 40]
# A1: [0, 0, 15, 25]
# A2: [15, 25, 35]
# A3: [25, 35, 40, 40]
# Modified A3: [20, 30, 40, 40]

# H: [0, 100]
# B1: [0, 0, 30, 50]
# B2: [30, 50, 70]
# B3: [50, 70, 100, 100]

# u: [0, 100]
# C1: [0, 0, 30, 50]
# C2: [30, 50, 70]
# C3: [50, 70, 100, 100]

def get_T_mems(T, modified_A3=False):
    mu_A1 = mu_trap(np.array([T]), 0, 0, 15, 25)[0]
    mu_A2 = mu_tri(np.array([T]), 15, 25, 35)[0]
    if not modified_A3:
        mu_A3 = mu_trap(np.array([T]), 25, 35, 40, 40)[0]
    else:
        mu_A3 = mu_trap(np.array([T]), 20, 30, 40, 40)[0]
    return mu_A1, mu_A2, mu_A3

def get_H_mems(H):
    mu_B1 = mu_trap(np.array([H]), 0, 0, 30, 50)[0]
    mu_B2 = mu_tri(np.array([H]), 30, 50, 70)[0]
    mu_B3 = mu_trap(np.array([H]), 50, 70, 100, 100)[0]
    return mu_B1, mu_B2, mu_B3

# Rules matrix (Table II):
# Consequent labels for (A_i, B_j):
# A1: B1->C1, B2->C1, B3->C2
# A2: B1->C1, B2->C2, B3->C3
# A3: B1->C2, B2->C3, B3->C3

rules = [
    # (T_idx, H_idx, Consequent)
    (1, 1, 'C1'), # R1
    (1, 2, 'C1'), # R2
    (1, 3, 'C2'), # R3
    (2, 1, 'C1'), # R4
    (2, 2, 'C2'), # R5
    (2, 3, 'C3'), # R6
    (3, 1, 'C2'), # R7
    (3, 2, 'C3'), # R8
    (3, 3, 'C3'), # R9
]

u_grid = np.linspace(0, 100, 11) # [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
mu_C1 = mu_trap(u_grid, 0, 0, 30, 50)
mu_C2 = mu_tri(u_grid, 30, 50, 70)
mu_C3 = mu_trap(u_grid, 50, 70, 100, 100)

C_dict = {
    'C1': mu_C1,
    'C2': mu_C2,
    'C3': mu_C3
}

def evaluate_fuzzy(T, H, modified_A3=False):
    mu_A = get_T_mems(T, modified_A3)
    mu_B = get_H_mems(H)
    
    firing_strengths = []
    mu_out = np.zeros_like(u_grid)
    rule_details = []
    
    for r_idx, (ai, bi, c_name) in enumerate(rules):
        alpha = min(mu_A[ai-1], mu_B[bi-1])
        firing_strengths.append(alpha)
        clipped_c = np.minimum(alpha, C_dict[c_name])
        mu_out = np.maximum(mu_out, clipped_c)
        rule_details.append((r_idx+1, f"A{ai}", f"B{bi}", c_name, alpha, clipped_c))
        
    num = np.sum(u_grid * mu_out)
    den = np.sum(mu_out)
    u_star = num / den if den > 0 else 0.0
    return u_star, num, den, mu_out, rule_details, mu_A, mu_B

def evaluate_crisp(T, H):
    if T >= 30 or (T >= 25 and H >= 70):
        return 85.0
    elif T >= 20:
        return 50.0
    else:
        return 15.0

test_cases = [
    (10, 20),
    (20, 60),
    (25, 50),
    (32, 85),
    (40, 100)
]

print("=== 5 TEST CASES RESULTS ===")
print(f"{'Case':<5} | {'(T, H)':<10} | {'Crisp':<8} | {'Fuzzy Orig':<12} | {'Fuzzy Mod':<12} | {'Diff (Mod-Orig)':<15}")
print("-" * 75)

for idx, (T, H) in enumerate(test_cases, 1):
    u_crisp = evaluate_crisp(T, H)
    u_orig, num_o, den_o, mu_out_o, _, _, _ = evaluate_fuzzy(T, H, modified_A3=False)
    u_mod, num_m, den_m, mu_out_m, _, _, _ = evaluate_fuzzy(T, H, modified_A3=True)
    diff = u_mod - u_orig
    print(f"{idx:<5} | ({T:>2}, {H:>3})   | {u_crisp:>6.1f}% | {u_orig:>10.2f}%  | {u_mod:>10.2f}%  | {diff:>+13.2f}%")

print("\n=== DETAILED WORKED EXAMPLE: Case 2 (20, 60) ===")
u_star, num, den, mu_out, rule_details, mu_A, mu_B = evaluate_fuzzy(20, 60, False)
print(f"Inputs: T = 20 deg C, H = 60%")
print(f"Temperature Memberships:")
print(f"  mu_A1(20) = (25 - 20) / (25 - 15) = 5/10 = {mu_A[0]:.2f}")
print(f"  mu_A2(20) = (20 - 15) / (25 - 15) = 5/10 = {mu_A[1]:.2f}")
print(f"  mu_A3(20) = {mu_A[2]:.2f}")
print(f"Humidity Memberships:")
print(f"  mu_B1(60) = {mu_B[0]:.2f}")
print(f"  mu_B2(60) = (70 - 60) / (70 - 50) = 10/20 = {mu_B[1]:.2f}")
print(f"  mu_B3(60) = (60 - 50) / (70 - 50) = 10/20 = {mu_B[2]:.2f}")

print("\nRules evaluation:")
for r, a, b, c, alpha, _ in rule_details:
    status = f"ACTIVE (alpha = {alpha:.2f})" if alpha > 0 else "INACTIVE (alpha = 0)"
    print(f"  Rule {r}: IF T is {a} AND H is {b} THEN u is {c} => {status}")

print("\nAggregated envelope mu_out on grid [0, 10, ..., 100]:")
for uj, val in zip(u_grid, mu_out):
    print(f"  u = {uj:3.0f}%: mu_out = {val:.2f}")

print(f"\nCentroid Calculation:")
print(f"  Numerator   = sum(u_j * mu_out(u_j)) = {num:.2f}")
print(f"  Denominator = sum(mu_out(u_j))       = {den:.2f}")
print(f"  Centroid u* = {num:.2f} / {den:.2f}  = {u_star:.2f}%")
