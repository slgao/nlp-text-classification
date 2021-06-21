import spacy
import joblib
import nltk
import numpy as np
import math

from pathlib import Path
from typing import List
from gensim.models import fasttext
from gensim.models import KeyedVectors
from sklearn.svm import SVC
from sklearn.metrics import precision_recall_fscore_support

# plotting
from sklearn.metrics import plot_precision_recall_curve
import matplotlib.pyplot as plt

# better sentence splitting
# NOTE: this needs to be imported for the nlp.add_pipe in the ensemble to work.
# Ignore your IDE's suggestions to remove it.
from utils import set_custom_sentence_boundary_rules


class WordEmbeddingSVMClassifier:
    def __init__(self,
                 *,
                 topic: str = None,
                 embeddings_path: Path = None,
                 kernel='linear',
                 normalize_tokens=True,
                 nlp=None,
                 embeddings=None,
                 **kwargs
                 ):
        """
        Parameters
        ----------
        topic
            The topic this classifier should detect.
        embeddings_path
            Path to a .bin or .vec file containing trained word embeddings.
        kernel
            The kernel to be used by the Support Vector Classifer. See scikit-learn's documentation.
        normalize_tokens
            Whether to normalize each token by stemming it, lowercasing it and finally appending its part of speech.
            Choose this option depending on the used word embedding model.
        nlp
            A spaCy nlp instance. If not provided, the german de_core_news_md will be loaded.
        embeddings
            A gensim instance of loaded word embeddings. If not provided, the embeddings will be loaded from
            the embeddings_path.
        kwargs
            Further keyword arguments are ignored.
        """

        assert topic is not None, 'No topic provided!'
        assert embeddings_path is not None, 'No embeddings provided!'

        self.topic = topic
        self.embeddings_path = embeddings_path
        self.kernel = kernel
        self.normalize_tokens = normalize_tokens
        self.nlp = nlp if nlp else spacy.load('de_core_news_md', disable=['ner'])
        self.stemmer = nltk.stem.snowball.GermanStemmer()
        self.embeddings = embeddings if embeddings else self.load_embeddings(embeddings_path)
        self.normalize_tokens = normalize_tokens

        self.clf = SVC(kernel=kernel, probability=True, class_weight='balanced')
        self.threshold = .5

    @classmethod
    def load_embeddings(cls, embeddings_path: Path):
        if embeddings_path.suffix == '.bin':
            return fasttext.load_facebook_vectors(str(embeddings_path))

        return KeyedVectors.load_word2vec_format(str(embeddings_path))

    def _featurize_doc(self, doc):
        filtered_tokens = [t for t in doc if t.pos_ in ['NOUN', 'PROPN', 'ADJ', 'VERB']]

        if self.normalize_tokens:
            normalized_tokens = [f"{self.stemmer.stem(t.text).lower()}_{t.pos_}" for t in filtered_tokens]
        else:
            normalized_tokens = [t.text for t in filtered_tokens]

        vectors = [self.embeddings[t] for t in normalized_tokens if t in self.embeddings]
        if len(vectors) == 0:
            return np.zeros(300)

        return np.mean(vectors, axis=0)

    def _featurize_sentences(self, sentences: List[str]):
        for doc in self.nlp.pipe(sentences, batch_size=16):
            yield self._featurize_doc(doc)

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
    def load(cls, path: Path, nlp=None, embeddings=None):
        clf = joblib.load(str(path / 'clf.joblib'))
        meta = joblib.load(str(path / 'clf-meta.joblib'))

        instance = cls(**meta, nlp=nlp, embeddings=embeddings)
        instance.clf = clf
        instance.threshold = meta['threshold']

        return instance

    def store(self, path: Path):
        model_dir = path / self.topic
        model_dir.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.clf, str(model_dir / 'clf.joblib'))
        joblib.dump(dict(
            topic=self.topic,
            embeddings_path=self.embeddings_path,
            kernel=self.kernel,
            normalize_tokens=self.normalize_tokens,
            threshold=self.threshold,
        ), str(model_dir / 'clf-meta.joblib'))


class WESEnsemble:
    def __init__(self, *, classifier_dir: Path, embeddings_path: Path = None):
        """
        Parameters
        ----------
        classifier_dir
            The directory containing all classifiers to be loaded in the ensemble,
            as passed to WordEmbeddingSVMClassifier.store()
        embeddings_path
            The path to the word embeddings to be used. Note that all classifiers in
            the ensemble need to be trained on these exact embeddings for everything to
            work as expected.
        """
        self.nlp = spacy.load('de_core_news_md', disable=['ner'])
        self.nlp.add_pipe('set_custom_sentence_boundary_rules', before="parser")
        self.embeddings = WordEmbeddingSVMClassifier.load_embeddings(embeddings_path)
        self.classifiers = []

        for path in classifier_dir.iterdir():
            self.classifiers.append(WordEmbeddingSVMClassifier.load(path, nlp=self.nlp, embeddings=self.embeddings))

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
