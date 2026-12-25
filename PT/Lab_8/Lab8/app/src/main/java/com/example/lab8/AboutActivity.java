package com.example.lab8;

import android.os.Bundle;

public class AboutActivity extends SwipeActivity {

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_about);
        findViewById(R.id.btnBack).setOnClickListener(v -> finish());
    }

    @Override
    public void onSwipeLeft() {
    }

    @Override
    public void onSwipeRight() {
        finish();
    }
}
