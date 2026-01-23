//Вариант 6
package example;

import javafx.application.Application;
import javafx.application.Platform;
import javafx.geometry.Insets;
import javafx.scene.Scene;
import javafx.scene.control.*;
import javafx.scene.layout.VBox;
import javafx.stage.Stage;

import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class Main extends Application {
    private final CurrencyConverter converter = new CurrencyConverter();
    private final ExecutorService executor = Executors.newCachedThreadPool();

    @Override
    public void start(Stage stage) {
        ComboBox<String> fromCurrency = new ComboBox<>();
        ComboBox<String> toCurrency = new ComboBox<>();
        TextField amountField = new TextField();
        Button convertButton = new Button("Конвертировать");
        Label resultLabel = new Label();

        fromCurrency.getItems().addAll(converter.getAvailableCurrencies());
        toCurrency.getItems().addAll(converter.getAvailableCurrencies());
        fromCurrency.setValue(converter.getAvailableCurrencies().get(0));
        toCurrency.setValue(converter.getAvailableCurrencies().get(1));

        VBox layout = new VBox(10, new Label("Исходная валюта"), fromCurrency,
                new Label("Целевая валюта"), toCurrency,
                new Label("Сумма"), amountField, convertButton, resultLabel);
        layout.setPadding(new Insets(20));
        fromCurrency.setOnAction(e -> {
            if (fromCurrency.getValue().equals(toCurrency.getValue())) {
                toCurrency.getSelectionModel().selectNext();
            }
        });
        toCurrency.setOnAction(e -> {
            if (toCurrency.getValue().equals(fromCurrency.getValue())) {
                fromCurrency.getSelectionModel().selectNext();
            }
        });

        convertButton.setOnAction(event -> {
            String from = fromCurrency.getValue();
            String to = toCurrency.getValue();
            String amountText = amountField.getText();
            resultLabel.setText("Пожалуйста, подождите...");

            executor.submit(() -> {
                try {
                    double amount = Double.parseDouble(amountText);
                    double result = converter.convert(from, to, amount);

                    Platform.runLater(() -> resultLabel.setText(String.format("%.2f %s", result, to)));
                } catch (NumberFormatException e) {
                    Platform.runLater(() -> resultLabel.setText("Некорректная сумма!"));
                } catch (Exception e) {
                    Platform.runLater(() -> resultLabel.setText("Ошибка: " + e.getMessage()));
                }
            });
        });

        stage.setScene(new Scene(layout, 300, 400));
        stage.setTitle("Конвертер валют");
        stage.show();
    }

    @Override
    public void stop() throws Exception {
        super.stop();
        executor.shutdown();
    }

    public static void main(String[] args) {
        launch(args);
    }
}