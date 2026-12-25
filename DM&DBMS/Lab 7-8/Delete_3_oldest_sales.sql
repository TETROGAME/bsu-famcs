-- Создаем табличную переменную, чтобы запомнить, какие именно ID мы собираемся удалять
DECLARE @SalesToDelete TABLE (sale_id INT);

-- Находим 3 самые старые продажи и сохраняем их ID
INSERT INTO @SalesToDelete (sale_id)
SELECT TOP (3) sale_id
FROM [dbo].[Sales]
ORDER BY sale_date ASC;

-- Проверяем, нашли ли мы что-нибудь (на случай, если таблица уже пустая)
IF EXISTS (SELECT 1 FROM @SalesToDelete)
    BEGIN
        -- Начинаем транзакцию. Если что-то пойдет не так на середине, база откатит всё назад.
        BEGIN TRANSACTION;

        BEGIN TRY
            -- Шаг 1: Удаляем дочерние записи (позиции в чеках)
            DELETE FROM [dbo].[Sales_lines]
            WHERE sale_id IN (SELECT sale_id FROM @SalesToDelete);

            -- Шаг 2: Удаляем родительские записи (сами чеки)
            DELETE FROM [dbo].[Sales]
            WHERE sale_id IN (SELECT sale_id FROM @SalesToDelete);

            -- Если обе команды прошли успешно, фиксируем изменения
            COMMIT TRANSACTION;

            PRINT 'Успешно удалено 3 старых чека и все связанные с ними позиции.';
        END TRY
        BEGIN CATCH
            -- Если произошла ошибка, отменяем все удаления
            ROLLBACK TRANSACTION;
            PRINT 'Произошла ошибка при удалении. Изменения отменены.';
            -- Выводим текст ошибки для диагностики
            PRINT ERROR_MESSAGE();
        END CATCH
    END
ELSE
    BEGIN
        PRINT 'Нет продаж для удаления.';
    END
GO



-- Выбираем случайную жертву (например, товар №42)
DECLARE @VictimProductId INT = 42;

-- Удаляем ВСЕ записи об этом товаре из строк чеков
DELETE FROM [dbo].[Sales_lines]
WHERE product_id = @VictimProductId;

PRINT 'Все продажи товара №42 успешно удалены из базы!';