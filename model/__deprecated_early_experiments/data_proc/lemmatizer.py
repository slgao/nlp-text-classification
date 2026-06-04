#! /usr/bin/env python
# coding=utf-8
# ================================================================
#   Copyright (C) 2021 * Ltd. All rights reserved.
#
#   Editor      : EMACS
#   File name   : lemmatizer.py
#   Author      : Shulin Gao
#   Created date: Do Mai 27 2021 19:35:37
#   Description :
#
# ================================================================
from collections import defaultdict
from typing import List

import nltk
import pathlib
import spacy
from spacy.language import Language
from spacy_iwnlp import spaCyIWNLP


class Lemmatizer(object):
    """Lemmatize text

    """

    def __init__(self, nlp=None, stemmer=None, lemma_strategy=None):
        """Initialize Lemmatizer object

        :param nlp: model
        :returns: Lemmatizer object

        """
        super(Lemmatizer, self).__init__()
        # self.args = args
        self.nlp = nlp
        self.stemmer = stemmer
        self.base_form_dict = defaultdict(set)
        self.available_lemma_strategy = [
            'stemmer', 'iwnlp+stemmer', 'lemma+stemmer', 'lemma'
        ]
        if lemma_strategy is not None:
            self.load_model()
            self.init_strategy(
                lemma_strategy
            )  # ['stemmer', 'iwnlp+stemmer', 'lemma+stemmer', 'lemma']

    def load_model(self, model='de_core_news_md'):
        """load default german language model

        :returns: loaded model

        """
        self.nlp = spacy.load(model)
        return self.nlp

    def init_stemmer(self):
        self.stemmer = nltk.stem.snowball.GermanStemmer()

    def init_strategy(self, lemma_strategy):
        self.lemma_strategy = lemma_strategy
        if lemma_strategy not in self.available_lemma_strategy:
            print(
                f"Please select the right lemmatization strategy: {self.available_lemma_strategy}"
            )
            assert (lemma_strategy in self.available_lemma_strategy)
        if lemma_strategy == 'stemmer':
            self.init_pipeline(False, False)
            self.init_stemmer()
        elif lemma_strategy == 'iwnlp+stemmer':
            self.init_pipeline(False, True)
            self.init_stemmer()
        elif lemma_strategy == 'lemma+stemmer':
            self.init_pipeline(True, False)
            self.init_stemmer()
        else:
            self.init_pipeline(True, False)

    def init_pipeline(self, spacy_lemmatizer=False, iwnlp_lemmatizer=True):
        assert (not spacy_lemmatizer == iwnlp_lemmatizer == True)
        # clear the base form dict if reinitialize the pipeline.
        self.base_form_dict.clear()
        self.nlp.disable_pipe('ner')
        if not iwnlp_lemmatizer:
            if 'iwnlp' in self.nlp.pipe_names:
                self.nlp.disable_pipe('iwnlp')
        if not spacy_lemmatizer:
            self.nlp.disable_pipe('lemmatizer')
            if iwnlp_lemmatizer:
                if 'iwnlp' not in self.nlp.pipe_names:
                    self.nlp.add_pipe('iwnlp')
        else:
            self.nlp.enable_pipe('lemmatizer')
        return self.nlp

    def token_normalizer(self, t):
        """Normalize a token for embedding training
        This normalizer depends on our lemmatize and stemming strategy

        :param t: spaCy Token object
        :returns: normaized token as string

        """
        if self.lemma_strategy == 'stemmer':
            return self.stemming_token(t) + '_' + t.pos_
        if self.lemma_strategy == 'iwnlp+stemmer':
            return self.stemming_token(
                t
            ) + '_' + t.pos_ if t._.iwnlp_lemmas is None else t._.iwnlp_lemmas[
                0] + '_' + t.pos_
        if self.lemma_strategy == 'lemma+stemmer':
            return self.stemming_token(t) + '_' + t.pos_ if (
                t.lemma_ == t.text) else t.lemma_ + '_' + t.pos_
        if self.lemma_strategy == 'lemma':
            return t.lemma_ + '_' + t.pos_

    def lemmatize(self, text_in: List[str], concat: bool = False) -> List[str]:
        """do lemmatization on string list
    
        """
        for text in text_in:
            yield self.lemma(text, concat)

    def lemma(self, text: str, concat: bool = False):
        """do lemmatization on single string object
    
        :param text: string needs to be lemmatized
        :returns: lemmatized string
    
        """
        doc = self.nlp(text)
        # go through lemmatizer and stemmer
        # Lemmatization and stemming strategy can be changed here.
        if self.lemma_strategy == 'lemma':
            _text = self.spacy_lemmatize(doc, concat)
        elif self.lemma_strategy == 'iwnlp+stemmer':
            _text = self.iwnlp_lemmatize_stem(doc, concat)
        elif self.lemma_strategy == 'stemmer':
            _text = self.stemming_doc(doc, concat)
        else:
            _text = self.spacy_lemmatize_stem(doc, concat)
        return _text

    def stemming_token(self, t) -> str:
        """ use ntlk snowball to get token stem

        :param t: spaCy token
        :returns: text after stemming for the token

        """
        return self.stemmer.stem(t.text)

    def stemming_doc(self, doc, concat=False):
        """do stemming on the spaCy doc object

        :param doc: spaCy doc object
        :returns: text after stemming for the doc

        """
        tokens = [self.stemming_token(t) for t in doc]
        if concat:
            return ' '.join(tokens)
        else:
            return tokens

    def iwnlp_lemmatize_stem(self, doc, concat=False):
        tokens = [
            self.stemming_token(t)
            if t._.iwnlp_lemmas is None else t._.iwnlp_lemmas[0] for t in doc
        ]
        if concat:
            return ' '.join(tokens)
        else:
            return tokens

    def spacy_lemmatize(self, doc, concat=False):
        """do text lemmatization with spacy default lemmatizer

        :param doc: spaCy doc object
        :returns: string after lemmatization

        """
        tokens = [t.lemma_ for t in doc]
        if concat:
            return ' '.join(tokens)
        else:
            return tokens

    def spacy_lemmatize_stem(self, doc, concat=False):
        """do text lemmatization with spacy default lemmatizer and nltk snowball stemmer

        :param doc: spaCy doc object
        :returns: string after lemmatization

        """
        tokens = [
            self.stemming_token(t) if (t.lemma_ == t.text) else t.lemma_
            for t in doc
        ]
        if concat:
            return ' '.join(tokens)
        else:
            return tokens

    def iwnlp_lemmatize(self, doc, concat=False):
        """do text lemmatization with iwnlp

        :param doc: spaCy doc object
        :returns: string after lemmatization

        """
        tokens = [
            t._.iwnlp_lemmas[0] if t._.iwnlp_lemmas is not None else t.text
            for t in doc
        ]
        if concat:
            return ' '.join(tokens)
        else:
            return tokens

    def base_form_dict_spcy(self, doc, filter_noun=False):
        for t in doc:
            if filter_noun:
                if t.pos_ == 'NOUN':
                    self.base_form_dict[t.lemma_].add(t.text)
            else:
                self.base_form_dict[t.lemma_].add(t.text)

    def base_form_dict_stem(self, doc, filter_noun=False):
        for t in doc:
            if filter_noun:
                if t.pos_ == 'NOUN':
                    self.base_form_dict[self.stemming_token(t)].add(t.text)
            else:
                self.base_form_dict[self.stemming_token(t)].add(t.text)

    def base_form_dict_spcy_stem(self, doc, filter_noun=False):
        for t in doc:
            if filter_noun:
                if t.pos_ == 'NOUN':
                    key = self.stemming_token(t) if (t.lemma_
                                                     == t.text) else t.lemma_
                    self.base_form_dict[key].add(t.text)
            else:
                key = self.stemming_token(t) if (t.lemma_
                                                 == t.text) else t.lemma_
                self.base_form_dict[key].add(t.text)

    def base_form_dict_iwnlp_stem(self, doc, filter_noun=False):
        for t in doc:
            if filter_noun:
                if t.pos_ == 'NOUN':
                    key = self.stemming_token(
                        t) if t._.iwnlp_lemmas is None else t._.iwnlp_lemmas[0]
                    self.base_form_dict[key].add(t.text)
            else:
                key = self.stemming_token(
                    t) if t._.iwnlp_lemmas is None else t._.iwnlp_lemmas[0]
                self.base_form_dict[key].add(t.text)

    @staticmethod
    @Language.component('iwnlp')
    def iwnlp(doc):
        """register to pipeline factory

        """
        current_path = pathlib.Path(__file__).parent.absolute()
        _iwnlp = spaCyIWNLP(
            lemmatizer_path=current_path.joinpath(
                './data/IWNLP.Lemmatizer_20181001.json').as_posix())
        _iwnlp(doc)
        return doc
