package example;

import java.io.IOException;
import java.util.*;
import java.util.concurrent.TimeUnit;

public class CurrencyConverter {
    private final Map<String, Double> rates = new HashMap<>();

    public CurrencyConverter() {
        loadRates();
    }

    private void loadRates() {
        try (var inputStream = getClass().getClassLoader().getResourceAsStream("rates.properties")) {
            if (inputStream == null) {
                throw new RuntimeException("Файл rates.properties не найден в ресурсах");
            }

            Properties properties = new Properties();
            properties.load(inputStream);

            for (String key : properties.stringPropertyNames()) {
                rates.put(key, Double.valueOf(properties.getProperty(key)));
            }
        } catch (IOException e) {
            throw new RuntimeException("Ошибка чтения файла rates.properties: " + e.getMessage());
        }
    }

    public List<String> getAvailableCurrencies() {
        Set<String> currencies = new HashSet<>();
        for (String key : rates.keySet()) {
            String[] parts = key.split("_TO_");
            if (parts.length == 2) {
                currencies.add(parts[0]);
                currencies.add(parts[1]);
            }
        }
        return new ArrayList<>(currencies);
    }

    public double convert(String from, String to, double amount) throws Exception {
        if (from.equals(to)) {
            return amount;
        }

        String key = from + "_TO_" + to;
        Double rate = rates.get(key);

        if (rate == null) {
            throw new Exception("Не найден курс для " + from + " -> " + to);
        }

        int SLEEPTIME_SECONDS = 1;
        TimeUnit.SECONDS.sleep(SLEEPTIME_SECONDS);

        return amount * rate;
    }
}