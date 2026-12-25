package com.example.lab8;

import android.content.Intent;
import android.os.Bundle;
import android.widget.TextView;

public class ResultActivity extends SwipeActivity {

    public static final String EXTRA_RESULT = "result";
    public static final String EXTRA_STEPS = "steps";

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_result);

        Intent intent = getIntent();
        ((TextView) findViewById(R.id.tvResultValue)).setText(intent.getStringExtra(EXTRA_RESULT));
        ((TextView) findViewById(R.id.tvSteps)).setText(intent.getStringExtra(EXTRA_STEPS));

        findViewById(R.id.btnBack).setOnClickListener(v -> finish());
        findViewById(R.id.btnAbout).setOnClickListener(v -> openAbout());
    }

    private void openAbout() {
        startActivity(new Intent(this, AboutActivity.class));
    }

    @Override
    public void onSwipeLeft() {
        openAbout();
    }

    @Override
    public void onSwipeRight() {
        finish();
    }
}
