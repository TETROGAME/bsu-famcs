import numpy as np

# Входные данные
variant = 22  # Дисперсия
n = 300  # Сколько чисел генерировать
nu = 0


def main():
    sigma_squared = variant
    sample = np.random.normal(loc=nu, scale=np.sqrt(sigma_squared), size=n)
    print(*sample, sep="\n")


if __name__ == "__main__":
    main()
