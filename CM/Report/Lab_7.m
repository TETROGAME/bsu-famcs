% Lab 7. Двумерная и трехмерная графика, циклы и обработка массивов
% Единый .m-скрипт для MATLAB

clear; clc; close all;

%% 1. Двумерная графика (2D)
% Условие: Построить график функции y(x) = sin(x) на отрезке [0, 10] с шагом 0.1.
% Сделать линию красной пунктирной, добавить маркеры «звездочки», подписать оси и включить сетку.
x = 0:0.1:10;
y = sin(x);

figure;
plot(x, y, 'r--*', 'LineWidth', 1.5, 'MarkerSize', 6);
xlabel('x');
ylabel('y = sin(x)');
title('Plot of y = sin(x)');
grid on;

%% 2. Несколько графиков в одном окне (hold on)
% Условие: Отобразить несколько функций на одном графике с помощью hold on.
x = 0:0.05:2*pi;

figure;
plot(x, sin(x), 'r-', 'LineWidth', 1.5); hold on;
plot(x, cos(x), 'b--', 'LineWidth', 1.5);
plot(x, sin(2*x), 'g-.', 'LineWidth', 1.5);
hold off;

xlabel('x'); ylabel('y');
title('Several Functions on One Plot');
legend('sin(x)', 'cos(x)', 'sin(2x)');
grid on;

%% 3. Разделение окна на подобласти (subplot)
% Условие: Разделить окно на несколько независимых областей с помощью команды subplot.
x = 0:0.05:2*pi;

figure;
subplot(2, 2, 1);
plot(x, sin(x), 'r'); title('sin(x)'); grid on;

subplot(2, 2, 2);
plot(x, cos(x), 'b'); title('cos(x)'); grid on;

subplot(2, 2, 3);
plot(x, tan(x), 'g'); title('tan(x)'); ylim([-5 5]); grid on;

subplot(2, 2, 4);
plot(x, sin(x).*cos(x), 'm'); title('sin(x)*cos(x)'); grid on;

%% 4. Трехмерная графика (3D): Поверхность
% Условие: Построить поверхность функции z(x, y) = sin(x)*cos(y) на области x ∈ [-3, 3], y ∈ [-3, 3].
[X, Y] = meshgrid(-3:0.1:3, -3:0.1:3);
Z = sin(X) .* cos(Y);

figure;
surf(X, Y, Z);
xlabel('x'); ylabel('y'); zlabel('z');
title('Surface z = sin(x)*cos(y)');
colorbar;
shading interp;
grid on;

%% 5. Трехмерная графика (3D): Пространственная линия
% Условие: Построить пространственную линию (спираль) с помощью plot3.
t = 0:0.01:10*pi;
x = cos(t);
y = sin(t);
z = t;

figure;
plot3(x, y, z, 'r-', 'LineWidth', 1.5);
xlabel('x'); ylabel('y'); zlabel('z');
title('3D Helix');
grid on;

%% 6. Циклы: Замена элементов вектора
% Условие: Дан одномерный массив (вектор). С помощью цикла найти все отрицательные элементы
% и заменить их на ноль, а положительные — возвести в квадрат.
v = [-3, 5, -7, 2, 0, -1, 4, -6, 8];

for i = 1:length(v)
    if v(i) < 0
        v(i) = 0;
    else
        v(i) = v(i)^2;
    end
end
disp('Result:');
disp(v);

%% 7. Циклы: Сумма элементов выше главной диагонали
% Условие: Найти сумму элементов квадратной матрицы, которые лежат выше главной диагонали.
A = [1 2 3; 4 5 6; 7 8 9];
[n, ~] = size(A);
S = 0;

for i = 1:n
    for j = i+1:n
        S = S + A(i, j);
    end
end
fprintf('Sum of elements above the main diagonal: %d\n', S);

%% 8. Циклы: Вычисление факториала
% Условие: Написать программу для вычисления факториала числа N! или произведения членов ряда
% без использования встроенной функции factorial. Найти N! (произведение всех чисел от 1 до N).
N = 7;
f = 1;
for k = 1:N
    f = f * k;
end
fprintf('%d! = %d\n', N, f);

%% 9. Циклы: Характеристики случайного массива
% Условие: Дан одномерный массив из 10 случайных чисел. Используя цикл, определить характеристики
% этого массива: сумма, среднее, максимум, минимум, количество и сумма положительных/отрицательных элементов.
rng('shuffle');
a = randi([-50, 50], 1, 10);
disp('Array:'); disp(a);

n = length(a);
sumPos = 0; cntPos = 0;
sumNeg = 0; cntNeg = 0;
sumAll = 0; maxVal = a(1); minVal = a(1);

for i = 1:n
    sumAll = sumAll + a(i);
    if a(i) > 0
        sumPos = sumPos + a(i);
        cntPos = cntPos + 1;
    elseif a(i) < 0
        sumNeg = sumNeg + a(i);
        cntNeg = cntNeg + 1;
    end
    if a(i) > maxVal, maxVal = a(i); end
    if a(i) < minVal, minVal = a(i); end
end

fprintf('Total sum: %d\n', sumAll);
fprintf('Mean value: %.2f\n', sumAll / n);
fprintf('Maximum: %d, Minimum: %d\n', maxVal, minVal);
fprintf('Positive elements: %d (sum = %d)\n', cntPos, sumPos);
fprintf('Negative elements: %d (sum = %d)\n', cntNeg, sumNeg);

%% 10. Циклы: Сумма элементов больше заданного числа C
% Условие: Найти сумму элементов, которые больше заданного числа C.
a = [3, 12, -5, 8, 20, -1, 15, 7];
C = 6;
S = 0;

for i = 1:length(a)
    if a(i) > C
        S = S + a(i);
    end
end
fprintf('Sum of elements greater than %d: %d\n', C, S);

%% 11. Циклы: Модификация матрицы по правилу
% Условие: Дана квадратная матрица размера N × N. Написать алгоритм, изменяющий элементы по правилу:
% если i > j, умножить элемент на i; иначе — прибавить i + j.
N = 4;
A = randi([-5, 5], N, N);

for i = 1:N
    for j = 1:N
        if i > j
            A(i, j) = A(i, j) * i;
        else
            A(i, j) = A(i, j) + i + j;
        end
    end
end
disp(A);

%% 12. Циклы: Обнуление элементов на главной диагонали и ниже
% Условие: Дана квадратная матрица размера N × N. Обнулить все элементы,
% стоящие на главной диагонали и ниже нее.
A = [1 2 3; 4 5 6; 7 8 9];
[n, ~] = size(A);

for i = 1:n
    for j = 1:i
        A(i, j) = 0;
    end
end
disp('Modified matrix:');
disp(A);

%% 13. Циклы: Сумма положительных и количество отрицательных
% Условие: Дан массив чисел. Написать алгоритм с использованием циклов и ветвлений,
% который посчитает сумму всех положительных элементов массива и количество отрицательных.
a = [4, -3, 7, -1, 0, 12, -8, 5, -2, 6];
sumPos = 0;
cntNeg = 0;

for i = 1:length(a)
    if a(i) > 0
        sumPos = sumPos + a(i);
    elseif a(i) < 0
        cntNeg = cntNeg + 1;
    end
end

fprintf('Sum of positive elements: %d\n', sumPos);
fprintf('Number of negative elements: %d\n', cntNeg);
