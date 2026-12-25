package com.example.lab8;

import android.content.Intent;
import android.os.Bundle;
import android.widget.CheckBox;
import android.widget.EditText;
import android.widget.RadioGroup;
import android.widget.TextView;
import android.widget.Toast;

public class MainActivity extends SwipeActivity {

    private static final String STATE_RESULT = "result";
    private static final String STATE_STEPS = "steps";
    private static final String STATE_TEXT = "text";

    private EditText etX;
    private EditText etA;
    private EditText etB;
    private RadioGroup rgPrecision;
    private CheckBox cbSteps;
    private TextView tvResult;

    private String lastResult;
    private String lastSteps;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        etX = findViewById(R.id.etX);
        etA = findViewById(R.id.etA);
        etB = findViewById(R.id.etB);
        rgPrecision = findViewById(R.id.rgPrecision);
        cbSteps = findViewById(R.id.cbSteps);
        tvResult = findViewById(R.id.tvResult);

        findViewById(R.id.btnCalc).setOnClickListener(v -> calculate());
        findViewById(R.id.btnClear).setOnClickListener(v -> clearAll());
        findViewById(R.id.btnDetails).setOnClickListener(v -> openResult());
        tvResult.setOnLongClickListener(v -> {
            clearAll();
            return true;
        });

        if (savedInstanceState != null) {
            lastResult = savedInstanceState.getString(STATE_RESULT);
            lastSteps = savedInstanceState.getString(STATE_STEPS);
            tvResult.setText(savedInstanceState.getString(STATE_TEXT, getString(R.string.result_placeholder)));
        }
    }

    @Override
    protected void onSaveInstanceState(Bundle outState) {
        super.onSaveInstanceState(outState);
        outState.putString(STATE_RESULT, lastResult);
        outState.putString(STATE_STEPS, lastSteps);
        outState.putString(STATE_TEXT, tvResult.getText().toString());
    }

    private Double readNumber(EditText field) {
        String text = field.getText().toString().trim().replace(',', '.');
        if (text.isEmpty()) {
            field.setError(getString(R.string.err_empty));
            return null;
        }
        if (!text.matches("-?\\d+(\\.\\d+)?")) {
            field.setError(getString(R.string.err_invalid));
            return null;
        }
        double value = Double.parseDouble(text);
        if (Double.isInfinite(value)) {
            field.setError(getString(R.string.err_invalid));
            return null;
        }
        return value;
    }

    private int precision() {
        int checked = rgPrecision.getCheckedRadioButtonId();
        if (checked == R.id.rb4) {
            return 4;
        }
        if (checked == R.id.rb6) {
            return 6;
        }
        return 2;
    }

    private void calculate() {
        Double x = readNumber(etX);
        Double a = readNumber(etA);
        Double b = readNumber(etB);
        lastResult = null;
        lastSteps = null;
        if (x == null || a == null || b == null) {
            tvResult.setText(R.string.err_input);
            return;
        }
        int decimals = precision();
        try {
            double y = Calculator.compute(x, a, b);
            lastResult = "Y = " + Calculator.format(y, decimals);
            lastSteps = Calculator.steps(x, a, b, y, decimals);
            tvResult.setText(cbSteps.isChecked() ? lastResult + "\n\n" + lastSteps : lastResult);
        } catch (ArithmeticException e) {
            tvResult.setText(e.getMessage());
        }
    }

    private void clearAll() {
        etX.setText("");
        etA.setText("");
        etB.setText("");
        etX.setError(null);
        etA.setError(null);
        etB.setError(null);
        tvResult.setText(R.string.result_placeholder);
        lastResult = null;
        lastSteps = null;
        etX.requestFocus();
    }

    private void openResult() {
        if (lastResult == null) {
            Toast.makeText(this, R.string.err_no_result, Toast.LENGTH_SHORT).show();
            return;
        }
        Intent intent = new Intent(this, ResultActivity.class);
        intent.putExtra(ResultActivity.EXTRA_RESULT, lastResult);
        intent.putExtra(ResultActivity.EXTRA_STEPS, lastSteps);
        startActivity(intent);
    }

    @Override
    public void onSwipeLeft() {
        openResult();
    }

    @Override
    public void onSwipeRight() {
    }
}
