import matplotlib.pyplot as plt
import numpy as np

# Define session range
sessions = np.arange(1, 61)

# Initial and target lung volume
V0 = 2.5
V_target = 4.5

# Linear model
def lung_volume_linear(t, V0, V_target, T):
    return V0 + (V_target - V0) * (t / T)

# Exponential model
def lung_volume_exp(t, V0, V_target, k=0.1):
    return V_target - (V_target - V0) * np.exp(-k * t)

# Logistic model
def lung_volume_logistic(t, V0, V_target, T):
    L = V_target
    k = 0.2
    x0 = T / 2
    return V0 + (L - V0) / (1 + np.exp(-k * (t - x0)))

# Power law of practice model
def lung_volume_power_law(n, V0, V_target, alpha=0.6):
    c = V_target - V0
    return V_target - c * (n ** -alpha)

# Calculate values
V_linear = lung_volume_linear(sessions, V0, V_target, 60)
V_exp = lung_volume_exp(sessions, V0, V_target)
V_logistic = lung_volume_logistic(sessions, V0, V_target, 60)
V_power = lung_volume_power_law(sessions, V0, V_target)

# Plot
plt.figure(figsize=(10, 6))
plt.plot(sessions, V_linear, label="Linear", linestyle='--')
plt.plot(sessions, V_exp, label="Exponential")
plt.plot(sessions, V_logistic, label="Logistic")
plt.plot(sessions, V_power, label="Power Law of Practice", linewidth=2)
plt.axhline(V_target, color='gray', linestyle=':', label="Target Volume")
plt.title("Lung Volume Progression Over Sessions")
plt.xlabel("Training Sessions")
plt.ylabel("Lung Volume (liters)")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()
