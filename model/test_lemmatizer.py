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

import random

from data_proc.lemmatizer import Lemmatizer
from data_proc.text import get_text

lemmatizer = Lemmatizer()
# load model
lemmatizer.load_model()
# initialize pipeline
lemmatizer.init_pipeline(spacy_lemmatizer=False, iwnlp_lemmatizer=True)
# initialize stemmer.
lemmatizer.init_stemmer()
# do lemmatization
# for text in lemmatizer.lemmatize(get_text()):
# show case the normalizer.
doc = lemmatizer.nlp(get_text()[0])
max_count = 30
rand_start = random.randint(0, len(doc))
count = 0
for t in doc[rand_start:]:
    token = lemmatizer.token_normalizer(t)
    count += 1
    print(token)
    if count > max_count:
        break
