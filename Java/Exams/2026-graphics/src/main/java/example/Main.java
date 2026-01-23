package example;

import javafx.application.Application;
import javafx.application.Platform;
import javafx.geometry.Insets;
import javafx.scene.Scene;
import javafx.scene.control.*;
import javafx.scene.layout.VBox;
import javafx.stage.Stage;

import java.util.ArrayList;
import java.util.List;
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
        Button convertAllButton = new Button("Конвертировать во все");
        Label resultLabel = new Label();

        resultLabel.setWrapText(true);

        List<String> currencies = converter.getAvailableCurrencies();
        fromCurrency.getItems().addAll(currencies);
        toCurrency.getItems().addAll(currencies);
        if (!currencies.isEmpty()) {
            fromCurrency.setValue(currencies.get(0));
            if (currencies.size() > 1) {
                toCurrency.setValue(currencies.get(1));
            } else {
                toCurrency.setValue(currencies.get(0));
            }
        }

        VBox layout = new VBox(
                10,
                new Label("Исходная валюта"), fromCurrency,
                new Label("Целевая валюта"), toCurrency,
                new Label("Сумма"), amountField,
                convertButton,
                convertAllButton,
                resultLabel
        );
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

        convertAllButton.setOnAction(event -> {
            String from = fromCurrency.getValue();
            String amountText = amountField.getText();
            resultLabel.setText("Пожалуйста, подождите...");

            executor.submit(() -> {
                try {
                    double amount = Double.parseDouble(amountText);
                    List<String> lines = new ArrayList<>();

                    for (String to : currencies) {
                        if (to.equals(from)) continue;
                        try {
                            double result = converter.convert(from, to, amount);
                            lines.add(String.format("%.2f %s", result, to));
                        } catch (Exception ex) {
                            lines.add(String.format("- %s: курс не найден", to));
                        }
                    }

                    Platform.runLater(() -> resultLabel.setText(String.join("\n", lines)));
                } catch (NumberFormatException e) {
                    Platform.runLater(() -> resultLabel.setText("Некорректная сумма!"));
                } catch (Exception e) {
                    Platform.runLater(() -> resultLabel.setText("Ошибка: " + e.getMessage()));
                }
            });
        });

        stage.setScene(new Scene(layout, 340, 460));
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