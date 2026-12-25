import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Исходные данные (июнь, 1957–1993 гг., T = 37)
data = [
    6.7,
    5.9,
    5.2,
    4.8,
    4.4,
    4.8,
    5.4,
    5.6,
    5.4,
    5.5,
    5.5,
    4.3,
    4.9,
    4.5,
    5.3,
    3.9,
    5.5,
    4.8,
    4.8,
    3.5,
    4.6,
    3.1,
    6.2,
    5.3,
    5.7,
    5.8,
    4.6,
    4.9,
    3.6,
    5.4,
    5.4,
    5.1,
    4.7,
    3.8,
    4.8,
    4.6,
    5.9,
]

y = pd.Series(data)
T = len(y)

# Расчёт АКФ r_s для s = 0 ... T-1 (при s = T-1 по конспекту r_{T-1} = 0)
lags = list(range(0, T))
acf_values = [0.0 if s == T - 1 else float(y.autocorr(lag=s)) for s in lags]

# Вывод таблицы значений
acf_df = pd.DataFrame({"s": lags, "r_s": np.round(acf_values, 4)})
print(acf_df.to_string(index=False))

# Цвета из твоей палитры (main.json)
C_PRIMARY = "#426B42"
C_TEXT = "#212820"
C_GRID = "#DFD9CB"
C_OUTLINE = "#ABA596"

plt.rcParams["axes.edgecolor"] = C_OUTLINE
plt.rcParams["axes.linewidth"] = 0.9

# Построение коррелограммы
fig, ax = plt.subplots(figsize=(10, 4.5), dpi=300)
fig.patch.set_facecolor("#FFFFFF")
ax.set_facecolor("#FFFFFF")

markerline, stemlines, baseline = ax.stem(lags, acf_values)
plt.setp(stemlines, color=C_PRIMARY, linewidth=1.8)
plt.setp(
    markerline, color=C_PRIMARY, marker="o", markersize=5.5, markeredgecolor=C_PRIMARY
)
plt.setp(baseline, color=C_TEXT, linewidth=0.9)

ax.set_title(
    "Автокорреляционная функция (коррелограмма)", fontsize=13.5, color=C_TEXT, pad=10
)
ax.set_xlabel("Сдвиг s", fontsize=11, color=C_TEXT, labelpad=6)
ax.set_ylabel("$r_s$", fontsize=11.5, color=C_TEXT, labelpad=6)

ax.set_xticks(range(0, T, 2))
ax.set_xlim(-1.0, T)
ax.set_ylim(-1.12, 1.12)
ax.tick_params(colors=C_TEXT, labelsize=9.5)

ax.grid(True, color=C_GRID, linestyle="-", linewidth=0.7, alpha=0.85)
ax.set_axisbelow(True)

plt.tight_layout()
plt.savefig("correlogram_final.png", dpi=300, facecolor="#FFFFFF")
plt.show()
