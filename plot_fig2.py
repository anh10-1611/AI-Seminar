import numpy as np
import matplotlib.pyplot as plt

# Generate Figure 2 for Worked Example (20, 60)
u = np.linspace(0, 100, 500)

def trap_cont(x, a, b, c, d):
    y = np.zeros_like(x)
    for i, v in enumerate(x):
        if a == b and v <= b:
            y[i] = 1.0 if v <= c else max(0.0, (d - v)/(d - c))
        elif c == d and v >= c:
            y[i] = 1.0 if v >= b else max(0.0, (v - a)/(b - a))
        else:
            if v < a or v > d:
                y[i] = 0.0
            elif a <= v < b:
                y[i] = (v - a)/(b - a)
            elif b <= v <= c:
                y[i] = 1.0
            elif c < v <= d:
                y[i] = (d - v)/(d - c)
    return y

def tri_cont(x, a, b, c):
    y = np.zeros_like(x)
    for i, v in enumerate(x):
        if v <= a or v >= c:
            y[i] = 0.0
        elif a < v <= b:
            y[i] = (v - a)/(b - a)
        else:
            y[i] = (c - v)/(c - b)
    return y

# Continuous curves
c1_full = trap_cont(u, 0, 0, 30, 50)
c2_full = tri_cont(u, 30, 50, 70)
c3_full = trap_cont(u, 50, 70, 100, 100)

# Firing strengths for (20, 60):
# C1 clipped at 0.5 (from R2)
# C2 clipped at 0.5 (from R3 and R5)
# C3 clipped at 0.5 (from R6)
c1_clip = np.minimum(0.5, c1_full)
c2_clip = np.minimum(0.5, c2_full)
c3_clip = np.minimum(0.5, c3_full)

env = np.maximum(c1_clip, np.maximum(c2_clip, c3_clip))

# Discrete grid points
u_grid = np.linspace(0, 100, 11)
mu_grid = np.full_like(u_grid, 0.5)

plt.figure(figsize=(8, 4.5), dpi=300)
plt.plot(u, c1_full, 'b--', alpha=0.3, label=r'$C_1$ (Slow) base')
plt.plot(u, c2_full, 'g--', alpha=0.3, label=r'$C_2$ (Medium) base')
plt.plot(u, c3_full, 'r--', alpha=0.3, label=r'$C_3$ (Fast) base')

plt.plot(u, c1_clip, 'b:', alpha=0.7, label=r'Clipped $C_1$ ($\alpha=0.5$)')
plt.plot(u, c2_clip, 'g:', alpha=0.7, label=r'Clipped $C_2$ ($\alpha=0.5$)')
plt.plot(u, c3_clip, 'r:', alpha=0.7, label=r'Clipped $C_3$ ($\alpha=0.5$)')

plt.fill_between(u, env, color='purple', alpha=0.2, label='Aggregated Envelope')
plt.plot(u, env, 'm-', linewidth=2, label=r'$\mu_{out}(u)$ Envelope')

plt.scatter(u_grid, mu_grid, color='darkred', zorder=5, label='11-Point Grid Samples')

# Centroid line
plt.axvline(x=50.0, color='black', linestyle='-', linewidth=2, label=r'Centroid $u^* = 50.0\%$')

plt.title('Worked Example: Clipped Consequents and Defuzzification for $(T=20^\circ\mathrm{C}, H=60\%)$', fontsize=11)
plt.xlabel('Fan Speed Command $u$ (%)', fontsize=10)
plt.ylabel('Membership Grade', fontsize=10)
plt.xlim(-2, 102)
plt.ylim(0, 1.05)
plt.grid(True, linestyle=':', alpha=0.6)
plt.legend(loc='upper right', fontsize=8, ncol=2)
plt.tight_layout()
plt.savefig('src/fig2.png')
print("Saved src/fig2.png")
