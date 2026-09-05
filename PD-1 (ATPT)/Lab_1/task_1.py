import numpy as np

# Входные данные
variant = 22  # Дисперсия
n = 300  # Сколько чисел генерировать
mu = 0  # Матожидание


def main():
    sigma_squared = variant
    sample = np.random.normal(loc=mu, scale=np.sqrt(sigma_squared), size=n)
    print(*sample, sep="\n")


if __name__ == "__main__":
    main()
