import java.util.ArrayList;
import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        ArrayList<Transaction> transactions = new ArrayList<>();
        Scanner scanner = new Scanner(System.in);
        int choice;

        do {
            System.out.println("\n--- Калькулятор финансовых операций ---");
            System.out.println("1. Добавить транзакцию");
            System.out.println("2. Показать все транзакции");
            System.out.println("3. Рассчитать текущий баланс");
            System.out.println("4. Показать транзакции определенного типа");
            System.out.println("5. Выход");
            System.out.print("Выберите пункт меню: ");

            choice = scanner.nextInt();
            scanner.nextLine();

            switch (choice) {
                case 1:
                    System.out.print("Введите дату: ");
                    String date = scanner.nextLine();

                    System.out.print("Введите описание: ");
                    String description = scanner.nextLine();

                    System.out.print("Введите сумму: ");
                    double amount = scanner.nextDouble();
                    scanner.nextLine();

                    System.out.print("Введите тип (Доход/Расход): ");
                    String type = scanner.nextLine();

                    transactions.add(new Transaction(date, description, amount, type));
                    System.out.println("Транзакция добавлена.");
                    break;

                case 2:
                    if (transactions.isEmpty()) {
                        System.out.println("Список транзакций пуст.");
                    } else {
                        for (Transaction t : transactions) {
                            System.out.println(t);
                        }
                    }
                    break;

                case 3:
                    double balance = 0;
                    for (Transaction t : transactions) {
                        if (t.getType().equalsIgnoreCase("Доход")) {
                            balance += t.getAmount();
                        } else if (t.getType().equalsIgnoreCase("Расход")) {
                            balance -= t.getAmount();
                        }
                    }
                    System.out.println("Текущий баланс: " + balance);
                    break;

                case 4:
                    System.out.print("Введите тип (Доход/Расход): ");
                    String searchType = scanner.nextLine();
                    boolean found = false;

                    for (Transaction t : transactions) {
                        if (t.getType().equalsIgnoreCase(searchType)) {
                            System.out.println(t);
                            found = true;
                        }
                    }

                    if (!found) {
                        System.out.println("Транзакции данного типа не найдены.");
                    }
                    break;

                case 5:
                    System.out.println("Выход из программы.");
                    break;

                default:
                    System.out.println("Неверный пункт меню.");
            }
        } while (choice != 5);

        scanner.close();
    }
}