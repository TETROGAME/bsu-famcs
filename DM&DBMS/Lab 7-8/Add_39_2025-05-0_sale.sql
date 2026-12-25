-- Начинаем транзакцию для безопасности
BEGIN TRANSACTION;
BEGIN TRY
    -- 1. Создаем шапку чека для магазина №39 на нужную дату со случайным временем
    INSERT INTO [dbo].[Sales] ([sale_date], [store_id])
    VALUES ('2025-05-01T14:30:00', 39);

    -- Запоминаем ID только что созданного чека
    DECLARE @NewSaleID INT = SCOPE_IDENTITY();

    -- 2. Пробиваем в этот чек пару товаров
    INSERT INTO [dbo].[Sales_lines] ([sale_id], [product_id], [quantity])
    VALUES
        (@NewSaleID, 1, 2.000),  -- 2 штуки Товара №1 (Кока-кола)
        (@NewSaleID, 42, 1.000); -- 1 штука Товара №42

    COMMIT TRANSACTION;
    PRINT N'Тестовая продажа для магазина №39 на 1 мая 2025 года успешно создана!';
END TRY
BEGIN CATCH
    ROLLBACK TRANSACTION;
    PRINT N'Произошла ошибка при создании тестовой записи.';
END CATCH
GO