import pandas as pd
import numpy as np
from pathlib import Path
from typing import Tuple, List


def load_training_data_from_csv(csv_path: Path, topic: str) -> Tuple[np.ndarray, np.ndarray]:
    """Returns (X,y) where X is a list of sentences, y is a list of labels, 1. if sentencec belongs to topic, 0. else"""
    df = pd.read_csv(csv_path)
    X = df.sentence.tolist()
    y = np.array(df.label == topic, dtype=np.float)

    return X, y
