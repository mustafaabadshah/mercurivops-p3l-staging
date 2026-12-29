"""Split the Iris data into a training file and a test file."""
from pathlib import Path

import pandas as pd
import yaml
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split

settings = yaml.safe_load(Path("params.yaml").read_text())["prepare"]
iris = load_iris()
frame = pd.DataFrame(iris.data, columns=["sepal_length", "sepal_width", "petal_length", "petal_width"])
frame["label"] = iris.target
train, test = train_test_split(frame, test_size=settings["test_size"], random_state=settings["seed"])
Path("data").mkdir(exist_ok=True)
train.to_csv("data/train.csv", index=False)
test.to_csv("data/test.csv", index=False)
