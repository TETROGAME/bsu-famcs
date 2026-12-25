DECLARE @LazyStoreId INT = 7;
DECLARE @TargetYear INT = 2025;

-- Начинаем транзакцию для безопасности
BEGIN TRANSACTION;

BEGIN TRY
    -- Шаг 1: Удаляем позиции чеков для этого магазина за 2025 год
    DELETE FROM [dbo].[Sales_lines]
    WHERE sale_id IN (
        SELECT sale_id
        FROM [dbo].[Sales]
        WHERE store_id = @LazyStoreId AND YEAR(sale_date) = @TargetYear
    );

    -- Шаг 2: Удаляем сами чеки (шапки)
    DELETE FROM [dbo].[Sales]
    WHERE store_id = @LazyStoreId AND YEAR(sale_date) = @TargetYear;

    COMMIT TRANSACTION;
    PRINT N'Все продажи для Магазина №7 за 2025 год успешно удалены!';
END TRY
BEGIN CATCH
    ROLLBACK TRANSACTION;
    PRINT 'Ошибка при удалении.';
END CATCH
GO