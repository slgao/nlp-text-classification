import pandas as pd
import numpy as np
from pathlib import Path
from typing import Tuple, List
from spacy import Language

BANNED_SENTENCE_SPLITTERS = ('GW', "'", '"', '\n', '\r', '/', '\\')


def load_training_data_from_csv(csv_path: Path, topic: str) -> Tuple[np.ndarray, np.ndarray]:
    """Returns (X,y) where X is a list of sentences, y is a list of labels, 1. if sentencec belongs to topic, 0. else"""
    df = pd.read_csv(csv_path)
    X = df.sentence.tolist()
    y = np.array(df.label == topic, dtype=np.float)

    return X, y


@Language.component('set_custom_sentence_boundary_rules')
def set_custom_sentence_boundary_rules(doc,
                                       banned_starts=BANNED_SENTENCE_SPLITTERS,
                                       banned_ends=BANNED_SENTENCE_SPLITTERS):
    """
    Prohibits the provided banned_start and banned_ends from being sentence starts and ends respectively.
    """

    for token in doc[:-1]:
        if token.text in banned_starts or not token.text.isalnum():
            doc[token.i].is_sent_start = False
        if token.text in banned_ends:
            doc[token.i + 1].is_sent_start = False
    return doc
