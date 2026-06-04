#! /usr/bin/env python
# coding=utf-8
# ================================================================
#   Copyright (C) 2021 * Ltd. All rights reserved.
#
#   Editor      : EMACS
#   File name   : test_lemmatizer.py
#   Author      : Shulin Gao
#   Created date: Do Mai 27 2021 22:09:35
#   Description :
#
# ================================================================

import random

from data_proc.lemmatizer import Lemmatizer
from data_proc.text import get_text

max_count = 30
count = 0
lemmatizer = Lemmatizer(lemma_strategy='stemmer')

# do lemmatization
# show case the normalizer.
doc = lemmatizer.nlp(get_text()[0])
rand_start = random.randint(0, len(doc))
for t in doc[rand_start:]:
    token = lemmatizer.token_normalizer(t)
    count += 1
    print(token)
    if count > max_count:
        break
