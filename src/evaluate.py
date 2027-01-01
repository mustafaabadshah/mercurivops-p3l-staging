"""Score the model on rows it has not seen, and fail if it is not good enough."""
import json
import sys
from pathlib import Path

import joblib
import pandas as pd
import yaml

minimum = yaml.safe_load(Path("params.yaml").read_text())["evaluate"]["min_accuracy"]
test = pd.read_csv("data/test.csv")
model = joblib.load("model/model.joblib")
accuracy = float(model.score(test.drop(columns="label").values, test["label"]))
Path("metrics.json").write_text(json.dumps({"accuracy": round(accuracy, 4), "test_rows": int(len(test))}) + "\n")
if accuracy < minimum:
    sys.exit(f"Accuracy {accuracy:.3f} is below the minimum {minimum}.")
