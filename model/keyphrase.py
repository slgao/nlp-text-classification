import spacy
import joblib
import nltk
import numpy as np
import pandas as pd
import math

from pathlib import Path
from typing import List
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics import precision_recall_fscore_support

# plotting
from sklearn.metrics import plot_precision_recall_curve
import matplotlib.pyplot as plt

# better sentence splitting
# NOTE: this needs to be imported for the nlp.add_pipe in the ensemble to work.
# Ignore your IDE's suggestions to remove it.
from utils import set_custom_sentence_boundary_rules


class KeyPhraseRandomForestClassifier:
    def __init__(self,
                 *,
                 topic: str = None,
                 keyphrase_path: Path = None,
                 keyphrases=None,
                 normalize_tokens=True,
                 nlp=None,
                 classifier_kwargs: dict = None,
                 **kwargs
                 ):
        """
        Parameters
        ----------
        topic
            The topic the classifier should detect.
        keyphrase_path
            Path to a csv file containing the keyphrases to be used. It should have a "keyphrase" column.
        keyphrases
            A list of keyphrases. If not provided, they will be loaded from keyphrase_path
        normalize_tokens
            hether to normalize each token by stemming it, lowercasing it and finally appending its part of speech.
            Choose this parameter depending on the used keyphrases.
        nlp
            A spaCy nlp instance. If not provided, the german de_core_news_md will be loaded.
        classifier_kwargs
            Keyword arguments to be passed to scikit-learn's Random Forest Classifier.
        kwargs
            Further keyword arguments will be ignored.
        """
        assert topic is not None, 'No topic provided!'
        assert keyphrase_path is not None, 'No keyphrases provided!'

        self.topic = topic
        self.keyphrase_path = keyphrase_path
        self.normalize_tokens = normalize_tokens
        self.nlp = nlp if nlp else spacy.load('de_core_news_md', disable=['ner'])
        self.stemmer = nltk.stem.snowball.GermanStemmer()
        self.keyphrases = keyphrases if keyphrases else self.load_keyphrases(keyphrase_path)
        self.cv = self.load_count_vectorizer()

        self.classifier_arguments = self.get_classifier_arguments(classifier_kwargs)
        self.clf = RandomForestClassifier(**self.classifier_arguments)
        self.threshold = .5

    @classmethod
    def load_keyphrases(cls, keyphrase_path: Path):
        df = pd.read_csv(str(keyphrase_path), dtype=str)
        keyphrases = df['keyphrase'].tolist()

        # also add all keywords within keyphrases
        keyphrases.extend([w for kp in keyphrases for w in kp.split(' ')])
        return set(keyphrases)

    def load_count_vectorizer(self):
        return CountVectorizer(
            vocabulary=self.keyphrases,
            binary=True,
            ngram_range=(1, 3),
            token_pattern="[^\s*]+",
            lowercase=False,
        )

    @classmethod
    def get_classifier_arguments(cls, overwriting_arguments):
        # These are the default classifier arguments that can be overwritten
        arguments = dict(class_weight='balanced_subsample', n_jobs=-1, n_estimators=1000, max_depth=5)

        if overwriting_arguments:
            arguments.update(overwriting_arguments)

        return arguments

    def _normalize_doc(self, doc):
        if self.normalize_tokens:
            document_text = ' '.join([f"{self.stemmer.stem(t.text).lower()}_{t.pos_}" for t in doc])
        else:
            document_text = ' '.join([t.text for t in doc])

        return document_text

    def _normalize_sentences(self, sentences: List[str]):
        for doc in self.nlp.pipe(sentences, batch_size=16):
            yield self._normalize_doc(doc)

    def _featurize_sentences(self, sentences: List[str]):
        return self.cv.transform(self._normalize_sentences(sentences)).toarray()

    def fit(self, X: List[str], y: np.ndarray):
        X_features = list(self._featurize_sentences(X))
        self.clf.fit(X_features, y)

    def adjust_for_precision(self, X, y, precision):
        X_features = list(self._featurize_sentences(X))

        # get positive samples
        pos_idx = np.where(y == 1)[0]
        positives = np.array(X_features)[pos_idx]
        # get the sorted scores for the positive class
        scores_sorted = sorted(self.clf.predict_proba(positives)[:, 1])
        # find the index of the score to match precision target
        idx_target_precision = math.ceil(precision * len(scores_sorted))
        # adjust threshold
        self.threshold = scores_sorted[idx_target_precision]

    def plot_precision_recall(self, X_test, y_test):
        X_features = list(self._featurize_sentences(X_test))
        curve = plot_precision_recall_curve(self.clf, X_features, y_test)
        curve.ax_.set_title('Precision Recall Curve')
        plt.show()

    def evaluate(self, X: List[str], y: np.ndarray):
        y_hat = self.predict(X)
        return precision_recall_fscore_support(y, y_hat, average='binary')[:3]

    def predict(self, sentences: List[str]):
        features = list(self._featurize_sentences(sentences))
        return np.array(self.clf.predict_proba(features)[:, 1] >= self.threshold, dtype=np.float)

    @classmethod
    def load(cls, path: Path, nlp=None, keyphrases=None):
        clf = joblib.load(str(path / 'clf.joblib'))
        meta = joblib.load(str(path / 'clf-meta.joblib'))

        instance = cls(**meta, nlp=nlp, keyphrases=keyphrases)
        instance.clf = clf
        instance.threshold = meta['threshold']

        return instance

    def store(self, path: Path):
        model_dir = path / self.topic
        model_dir.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.clf, str(model_dir / 'clf.joblib'))
        joblib.dump(dict(
            topic=self.topic,
            keyphrase_path=self.keyphrase_path,
            classifier_arguments=self.classifier_arguments,
            normalize_tokens=self.normalize_tokens,
            threshold=self.threshold,
        ), str(model_dir / 'clf-meta.joblib'))


class KPRFEnsemble:
    def __init__(self, *, classifier_dir: Path, keyphrase_path: Path):
        """
        Parameters
        ----------
        classifier_dir
            The directory containing all classifiers to be loaded in the ensemble,
            as passed to WordEmbeddingSVMClassifier.store()
        keyphrase_path
            The path to the keyphrases to be used. Note that all classifiers in
            the ensemble need to be trained on these exact keyphrases for everything to
            work as expected.
        """
        self.nlp = spacy.load('de_core_news_md', disable=['ner'])
        self.nlp.add_pipe('set_custom_sentence_boundary_rules', before="parser")
        self.keyphrases = KeyPhraseRandomForestClassifier.load_keyphrases(keyphrase_path)
        self.classifiers = []

        for path in classifier_dir.iterdir():
            self.classifiers.append(KeyPhraseRandomForestClassifier.load(
                path, nlp=self.nlp, keyphrases=self.keyphrases
            ))

    def predict(self, text: str):
        doc = self.nlp(text)
        sentences = [s for s in doc.sents if s.root.pos_ in ['VERB', 'AUX']]
        labels = []

        if not sentences:
            return labels

        sentence_texts = [s.text for s in sentences]
        sentence_predictions = [clf.predict(sentence_texts) for clf in self.classifiers]

        for i, sentence in enumerate(sentences):
            sentence_labels = [clf.topic for j, clf in enumerate(self.classifiers) if sentence_predictions[j][i] == 1]

            if sentence_labels:
                labels.append([sentence.start_char, sentence.end_char, ','.join(sentence_labels)])

        return labels
