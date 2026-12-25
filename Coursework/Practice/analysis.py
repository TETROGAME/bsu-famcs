import os
import warnings

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from arch import arch_model
from scipy import stats
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf
from statsmodels.stats.diagnostic import acorr_ljungbox, het_arch
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.stattools import adfuller

warnings.filterwarnings("ignore")
os.makedirs("figures", exist_ok=True)

# Настройки светлой темы графиков для курсовой
plt.rcParams.update(
    {
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.grid": True,
        "grid.alpha": 0.3,
        "font.size": 10,
    }
)

# ==============================================================================
# 4.1 ДАННЫЕ И ОПИСАТЕЛЬНЫЙ АНАЛИЗ
# ==============================================================================
df = pd.read_csv("usd_byn.csv", parse_dates=["Date"]).set_index("Date")
r = df["LogReturn"].dropna()
r_pct = r * 100  # Лог-доходности в процентах (устойчивее для MLE в ARIMA/GARCH)

print("=" * 65)
print("4.1 ОПИСАТЕЛЬНАЯ СТАТИСТИКА ЛОГ-ДОХОДНОСТЕЙ USD/BYN (%)")
print("=" * 65)
jb_stat, jb_p = stats.jarque_bera(r_pct)
desc = {
    "Наблюдений (N)": len(r_pct),
    "Среднее, %": r_pct.mean(),
    "Ст. отклонение, %": r_pct.std(),
    "Минимум, %": r_pct.min(),
    "Максимум, %": r_pct.max(),
    "Асимметрия (Skewness)": stats.skew(r_pct),
    "Изб. эксцесс (Excess Kurtosis)": stats.kurtosis(r_pct),
    "Jarque-Bera": jb_stat,
    "Jarque-Bera p-value": jb_p,
}
for k, v in desc.items():
    print(f"{k:32s}: {v:.6f}" if isinstance(v, float) else f"{k:32s}: {v}")

print("\n--- Расширенный тест Дики-Фуллера (ADF) ---")
for name, series in [
    ("Уровни курса P_t", df["Rate"]),
    ("Логарифм курса ln(P_t)", np.log(df["Rate"])),
    ("Лог-доходности r_t", r),
]:
    stat, pval, lags, *_ = adfuller(series)
    print(f"{name:24s}: stat = {stat:8.4f}, p-value = {pval:.4e}, lags = {lags}")

# График 1: Уровни курса и лог-доходности
fig, axes = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
axes[0].plot(df.index, df["Rate"], color="#1f77b4", lw=1.2)
axes[0].set_title("Официальный курс USD/BYN (НБРБ, рабочие дни)")
axes[0].set_ylabel("BYN за 1 USD")

axes[1].plot(r.index, r_pct, color="#d62728", lw=0.8)
axes[1].axhline(0, color="black", lw=0.7, ls="--")
axes[1].set_title("Дневные логарифмические доходности USD/BYN (%)")
axes[1].set_ylabel("Доходность, %")
axes[1].set_xlabel("Дата")
plt.tight_layout()
plt.savefig("figures/fig1_series_and_returns.png", dpi=300)
plt.close()

# График 2: Гистограмма доходностей vs нормальное распределение
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.hist(
    r_pct,
    bins=80,
    density=True,
    alpha=0.65,
    color="#1f77b4",
    label="Эмпирическое распределение",
)
x_grid = np.linspace(r_pct.min(), r_pct.max(), 400)
ax.plot(
    x_grid,
    stats.norm.pdf(x_grid, r_pct.mean(), r_pct.std()),
    color="#d62728",
    lw=1.8,
    label="Нормальное распределение",
)
ax.set_xlim(-3.5, 3.5)
ax.set_title("Распределение дневных лог-доходностей USD/BYN (в сравнении с нормальным)")
ax.set_xlabel("Лог-доходность, %")
ax.set_ylabel("Плотность")
ax.legend()
plt.tight_layout()
plt.savefig("figures/fig2_histogram.png", dpi=300)
plt.close()

# ==============================================================================
# 4.2 ПОДБОР МОДЕЛИ ARIMA И ДИАГНОСТИКА ОСТАТКОВ
# ==============================================================================
TEST_SIZE = 30
train, test = r_pct.iloc[:-TEST_SIZE], r_pct.iloc[-TEST_SIZE:]

# График 3: ACF и PACF доходностей (train)
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
plot_acf(train, lags=20, ax=axes[0], title="ACF лог-доходностей")
plot_pacf(train, lags=20, ax=axes[1], method="ywm", title="PACF лог-доходностей")
plt.tight_layout()
plt.savefig("figures/fig3_acf_pacf.png", dpi=300)
plt.close()

print("\n" + "=" * 65)
print("4.2 ПОДБОР ARIMA(p, 0, q) НА ЛОГ-ДОХОДНОСТЯХ (TRAIN)")
print("=" * 65)
grid = []
for p in range(4):
    for q in range(4):
        try:
            m = ARIMA(train, order=(p, 0, q)).fit()
            grid.append({"order": (p, 0, q), "AIC": m.aic, "BIC": m.bic})
        except Exception:
            pass

grid_df = pd.DataFrame(grid).sort_values("AIC").reset_index(drop=True)
print("Топ-5 моделей по AIC:")
print(grid_df.head(5).to_string(index=False))

best_order = grid_df.loc[0, "order"]
best_arima = ARIMA(train, order=best_order).fit()
print(f"\nВыбранная модель: ARIMA{best_order}")
print(best_arima.summary().tables[1])

# Диагностика остатков ARIMA
resid = best_arima.resid
print("\n--- Тест Льюнга-Бокса для остатков ARIMA ---")
print(
    acorr_ljungbox(
        resid, lags=[10, 20], model_df=best_order[0] + best_order[2], return_df=True
    )
)
print("\n--- Тест Льюнга-Бокса для квадратов остатков ARIMA ---")
print(acorr_ljungbox(resid**2, lags=[10, 20], return_df=True))
lm_stat, lm_pval, _, _ = het_arch(resid, nlags=10)
print(f"\nARCH-LM тест (10 лагов): stat = {lm_stat:.4f}, p-value = {lm_pval:.4e}")

# Прогноз на тестовую выборку и метрики качества
fc = best_arima.forecast(steps=TEST_SIZE)
mae = np.mean(np.abs(test.values - fc.values))
rmse = np.sqrt(np.mean((test.values - fc.values) ** 2))
naive_rmse = np.sqrt(np.mean(test.values**2))  # наивный прогноз r_hat = 0
print(
    f"\nПрогноз на тест ({TEST_SIZE} дн.): MAE = {mae:.4f}%, RMSE = {rmse:.4f}% (наивный RMSE = {naive_rmse:.4f}%)"
)

# ==============================================================================
# 4.3 МОДЕЛЬ GARCH(1, 1) И ПРОГНОЗ ВОЛАТИЛЬНОСТИ
# ==============================================================================
print("\n" + "=" * 65)
print("4.3 ОЦЕНКА GARCH(1, 1) НА ОСТАТКАХ ARIMA (NORMAL vs STUDENT-t)")
print("=" * 65)

garch_models = {}
for dist_name, dist_code in [("Normal", "normal"), ("Student-t", "t")]:
    gm = arch_model(resid, mean="Zero", vol="GARCH", p=1, q=1, dist=dist_code)
    res = gm.fit(disp="off")
    garch_models[dist_name] = res
    alpha1 = res.params["alpha[1]"]
    beta1 = res.params["beta[1]"]
    print(
        f"\nGARCH(1,1) [{dist_name}]: AIC = {res.aic:.2f}, BIC = {res.bic:.2f}, LogLik = {res.loglikelihood:.2f}"
    )
    print(f"alpha1 + beta1 = {alpha1 + beta1:.4f}")
    print(res.summary().tables[1])
    if dist_code == "t":
        print(res.summary().tables[2])

# Выбираем лучшую по AIC
best_garch_name = min(garch_models, key=lambda k: garch_models[k].aic)
best_garch = garch_models[best_garch_name]
print(f"\nЛучшая модель по AIC: GARCH(1,1) [{best_garch_name}]")

# Диагностика стандартизованных остатков
std_resid = best_garch.std_resid.dropna()
print("\n--- Льюнг-Бокс для стандартизованных остатков z_t ---")
print(acorr_ljungbox(std_resid, lags=[10, 20], return_df=True))
print("\n--- Льюнг-Бокс для квадратов стандартизованных остатков z_t^2 ---")
print(acorr_ljungbox(std_resid**2, lags=[10, 20], return_df=True))

# Прогноз условной волатильности на горизонт TEST_SIZE
garch_fc = best_garch.forecast(horizon=TEST_SIZE)
fc_vol = np.sqrt(garch_fc.variance.values[-1, :])

# График 4: Условная волатильность GARCH(1,1) и прогноз на 30 дней
fig, axes = plt.subplots(2, 1, figsize=(10, 6))
axes[0].plot(train.index, best_garch.conditional_volatility, color="#2ca02c", lw=1.1)
axes[0].set_title(f"Оценка условной волатильности σ_t - GARCH(1,1) [{best_garch_name}]")
axes[0].set_ylabel("Волатильность, %")

axes[1].plot(
    test.index,
    np.abs(test.values),
    color="#7f7f7f",
    alpha=0.7,
    lw=1.0,
    label="|r_t| (факт на тесте)",
)
axes[1].plot(test.index, fc_vol, color="#d62728", lw=1.8, label="Прогноз σ_t (GARCH)")
axes[1].set_title(f"Прогноз условной волатильности на {TEST_SIZE} рабочих дней")
axes[1].set_ylabel("Волатильность, %")
axes[1].set_xlabel("Дата")
axes[1].legend()
plt.tight_layout()
plt.savefig("figures/fig4_garch_volatility.png", dpi=300)
plt.close()

print("\nВсе графики сохранены в папку figures/.")
