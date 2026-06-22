from __future__ import annotations

from pathlib import Path

import pandas as pd

from .config import PATHS
from .features import build_pre_fight_features


REPORTS_DIR = PATHS.root / "reports"
MODELS_DIR = PATHS.root / "models"


def load_or_build_features() -> pd.DataFrame:
    feature_path = PATHS.processed / "ml_prefight_features.csv"
    if not feature_path.exists():
        return build_pre_fight_features()
    return pd.read_csv(feature_path, parse_dates=["event_date"])


def train_winner_baseline() -> tuple[Path, Path]:
    try:
        import joblib
        from sklearn.compose import ColumnTransformer
        from sklearn.impute import SimpleImputer
        from sklearn.linear_model import LogisticRegression
        from sklearn.metrics import accuracy_score, classification_report, roc_auc_score
        from sklearn.pipeline import Pipeline
        from sklearn.preprocessing import StandardScaler
    except ModuleNotFoundError as exc:
        raise ModuleNotFoundError(
            "ML baseline requires scikit-learn and joblib. Install them with: pip install -r requirements.txt"
        ) from exc

    features = load_or_build_features().sort_values(["event_date", "fight_id", "fighter_key"])
    feature_columns = [
        "is_title_fight",
        "prior_fights",
        "prior_win_rate",
        "prior_finish_rate",
        "prior_ko_rate",
        "prior_submission_rate",
        "prior_sig_strikes_per_minute",
    ]
    target = "is_winner"
    model_frame = features[["event_date", target, *feature_columns]].copy()
    model_frame[target] = model_frame[target].astype(int)

    if model_frame[target].nunique() < 2:
        raise ValueError("Winner baseline needs at least two target classes.")

    split_index = max(1, int(len(model_frame) * 0.70))
    train = model_frame.iloc[:split_index]
    test = model_frame.iloc[split_index:]
    if train[target].nunique() < 2:
        split_index = max(1, int(len(model_frame) * 0.50))
        train = model_frame.iloc[:split_index]
        test = model_frame.iloc[split_index:]
    if train[target].nunique() < 2 or test.empty:
        raise ValueError("Not enough class diversity for temporal train/test split.")

    pipeline = Pipeline(
        steps=[
            (
                "prep",
                ColumnTransformer(
                    transformers=[
                        (
                            "numeric",
                            Pipeline(steps=[("imputer", SimpleImputer(strategy="constant", fill_value=0)), ("scaler", StandardScaler())]),
                            feature_columns,
                        )
                    ],
                    remainder="drop",
                ),
            ),
            ("model", LogisticRegression(max_iter=1000, class_weight="balanced")),
        ]
    )
    pipeline.fit(train[feature_columns], train[target])
    predictions = pipeline.predict(test[feature_columns])
    probabilities = pipeline.predict_proba(test[feature_columns])[:, 1]

    accuracy = accuracy_score(test[target], predictions)
    auc = roc_auc_score(test[target], probabilities) if test[target].nunique() == 2 else float("nan")
    report = classification_report(test[target], predictions, zero_division=0)

    model = pipeline.named_steps["model"]
    coefficients = pd.DataFrame(
        {
            "feature": feature_columns,
            "coefficient": model.coef_[0],
            "absolute_importance": abs(model.coef_[0]),
        }
    ).sort_values("absolute_importance", ascending=False)

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    model_path = MODELS_DIR / "winner_logistic_regression.joblib"
    importance_path = REPORTS_DIR / "ml_feature_importance.csv"
    report_path = REPORTS_DIR / "ml_model_report.md"

    joblib.dump(pipeline, model_path)
    coefficients.to_csv(importance_path, index=False)
    report_path.write_text(
        "\n".join(
            [
                "# ML Baseline Report",
                "",
                "Target: `is_winner` at fighter-fight grain.",
                "",
                "Validation strategy: temporal split using the earliest rows for training and latest rows for testing.",
                "",
                f"Rows: {len(model_frame)}",
                f"Train rows: {len(train)}",
                f"Test rows: {len(test)}",
                f"Accuracy: {accuracy:.3f}",
                f"ROC AUC: {auc:.3f}",
                "",
                "## Classification Report",
                "",
                "```text",
                report,
                "```",
                "",
                "## Feature Importance",
                "",
                "| Feature | Coefficient | Absolute Importance |",
                "|---|---:|---:|",
                *[
                    f"| {row.feature} | {row.coefficient:.4f} | {row.absolute_importance:.4f} |"
                    for row in coefficients.itertuples(index=False)
                ],
                "",
                "Important caveat: this is a baseline model. For production, evaluate paired-fighter features, more historical data and calibration.",
            ]
        ),
        encoding="utf-8",
    )
    return report_path, model_path


def main() -> None:
    report_path, model_path = train_winner_baseline()
    print(f"Wrote {report_path}")
    print(f"Wrote {model_path}")


if __name__ == "__main__":
    main()
