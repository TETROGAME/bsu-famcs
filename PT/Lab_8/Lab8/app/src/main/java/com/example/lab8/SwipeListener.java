package com.example.lab8;

import android.view.GestureDetector;
import android.view.MotionEvent;

public class SwipeListener extends GestureDetector.SimpleOnGestureListener {

    public interface Callback {
        void onSwipeLeft();

        void onSwipeRight();
    }

    private static final int MIN_DISTANCE = 120;
    private static final int MIN_VELOCITY = 200;

    private final Callback callback;

    public SwipeListener(Callback callback) {
        this.callback = callback;
    }

    @Override
    public boolean onDown(MotionEvent e) {
        return true;
    }

    @Override
    public boolean onFling(MotionEvent e1, MotionEvent e2, float velocityX, float velocityY) {
        if (e1 == null || e2 == null) {
            return false;
        }
        float dx = e2.getX() - e1.getX();
        float dy = e2.getY() - e1.getY();
        boolean horizontal = Math.abs(dx) > Math.abs(dy);
        if (horizontal && Math.abs(dx) > MIN_DISTANCE && Math.abs(velocityX) > MIN_VELOCITY) {
            if (dx < 0) {
                callback.onSwipeLeft();
            } else {
                callback.onSwipeRight();
            }
            return true;
        }
        return false;
    }
}
