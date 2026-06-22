# ML Baseline Report

Target: `is_winner` at fighter-fight grain.

Validation strategy: temporal split using the earliest rows for training and latest rows for testing.

Rows: 200
Train rows: 140
Test rows: 60
Accuracy: 0.917
ROC AUC: 0.986

## Classification Report

```text
              precision    recall  f1-score   support

           0       0.86      1.00      0.92        30
           1       1.00      0.83      0.91        30

    accuracy                           0.92        60
   macro avg       0.93      0.92      0.92        60
weighted avg       0.93      0.92      0.92        60

```

## Feature Importance

| Feature | Coefficient | Absolute Importance |
|---|---:|---:|
| prior_win_rate | 1.5532 | 1.5532 |
| prior_fights | -1.5508 | 1.5508 |
| prior_finish_rate | 1.2953 | 1.2953 |
| prior_ko_rate | 1.1004 | 1.1004 |
| prior_submission_rate | 0.6841 | 0.6841 |
| prior_sig_strikes_per_minute | -0.6816 | 0.6816 |
| is_title_fight | 0.0143 | 0.0143 |

Important caveat: this is a baseline model. For production, evaluate paired-fighter features, more historical data and calibration.