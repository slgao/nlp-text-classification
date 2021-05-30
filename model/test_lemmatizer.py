#! /usr/bin/env python
# coding=utf-8
# ================================================================
#   Copyright (C) 2021 * Ltd. All rights reserved.
#
#   Editor      : EMACS
#   File name   : test_lemmatizer.py
#   Author      : YT
#   Created date: Do Mai 27 2021 22:09:35
#   Description :
#
# ================================================================

from data_proc.lemmatizer import Lemmatizer
from data_proc.text import get_text

lemmatizer = Lemmatizer()
# load model
lemmatizer.load_model()
# initialize pipeline
lemmatizer.init_pipeline(spacy_lemmatizer=True, iwnlp_lemmatizer=False)
# initialize stemmer.
lemmatizer.init_stemmer()
# do lemmatization
for text in lemmatizer.lemmatize(get_text()):
    print(text)
