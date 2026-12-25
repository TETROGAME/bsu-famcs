package com.example.lab8;

import java.util.Locale;

public final class Calculator {

    public static final String ERR_DIV_ZERO = "Операция недопустима: деление на 0 (a = 0)";
    public static final String ERR_OVERFLOW = "Результат слишком велик для вычисления";

    private Calculator() {
    }

    public static double compute(double x, double a, double b) {
        if (a == 0) {
            throw new ArithmeticException(ERR_DIV_ZERO);
        }
        double y = 3 * x * x - 7 * b / (7 * a) + b;
        if (Double.isNaN(y) || Double.isInfinite(y)) {
            throw new ArithmeticException(ERR_OVERFLOW);
        }
        return y;
    }

    public static String format(double value, int decimals) {
        String text = String.format(Locale.US, "%." + decimals + "f", value);
        if (text.matches("-0(\\.0+)?")) {
            text = text.substring(1);
        }
        return text;
    }

    public static String steps(double x, double a, double b, double y, int decimals) {
        return "Формула: Y = 3x² − 7b/(7a) + b\n"
                + "x = " + format(x, decimals) + ", a = " + format(a, decimals) + ", b = " + format(b, decimals) + "\n\n"
                + "1) 3x² = " + format(3 * x * x, decimals) + "\n"
                + "2) 7b = " + format(7 * b, decimals) + "\n"
                + "3) 7a = " + format(7 * a, decimals) + "\n"
                + "4) 7b/(7a) = " + format(7 * b / (7 * a), decimals) + "\n"
                + "5) Y = " + format(y, decimals);
    }
}
