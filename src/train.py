"""Train the model on the training file."""
from pathlib import Path

import joblib
import pandas as pd
import yaml
from sklearn.linear_model import LogisticRegression

settings = yaml.safe_load(Path("params.yaml").read_text())["train"]
train = pd.read_csv("data/train.csv")
model = LogisticRegression(max_iter=settings["max_iter"])
model.fit(train.drop(columns="label").values, train["label"])
Path("model").mkdir(exist_ok=True)
joblib.dump(model, "model/model.joblib")
