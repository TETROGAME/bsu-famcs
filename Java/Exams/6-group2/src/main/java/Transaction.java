public class Transaction {
    private String date;
    private String description;
    private double amount;
    private String type;

    public Transaction(String date, String description, double amount, String type) {
        this.date = date;
        this.description = description;
        this.amount = amount;
        this.type = type;
    }

    public String getType() {
        return type;
    }

    public double getAmount() {
        return amount;
    }

    @Override
    public String toString() {
        return "Дата: " + date +
                ", Описание: " + description +
                ", Сумма: " + amount +
                ", Тип: " + type;
    }
}