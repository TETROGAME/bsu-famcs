DECLARE @CurrentStore INT = 1;
DECLARE @SuperProductId INT = 1; -- Делаем Кока-колу хитом продаж
DECLARE @FreshSaleId INT;

PRINT N'Развозим и продаем Кока-колу по всем 50 магазинам...';

BEGIN TRANSACTION;
BEGIN TRY
    WHILE @CurrentStore <= 50
        BEGIN
            -- Создаем чек в текущем магазине
            INSERT INTO [dbo].[Sales] ([sale_date], [store_id])
            VALUES (GETDATE(), @CurrentStore);

            SET @FreshSaleId = SCOPE_IDENTITY();

            -- Добавляем Кока-колу в этот чек
            INSERT INTO [dbo].[Sales_lines] ([sale_id], [product_id], [quantity])
            VALUES (@FreshSaleId, @SuperProductId, 2.000);

            SET @CurrentStore = @CurrentStore + 1;
        END;

    COMMIT TRANSACTION;
    PRINT N'Успешно! Теперь у нас есть товар, проданный везде.';
END TRY
BEGIN CATCH
    ROLLBACK TRANSACTION;
    PRINT N'Что-то пошло не так...';
END CATCH
GO