#! /usr/bin/env python
# coding=utf-8
# ================================================================
#   Copyright (C) 2021 * Ltd. All rights reserved.
#
#   Editor      : EMACS
#   File name   : settings.py
#   Author      : Shulin Gao
#   Created date: So Mai 09 2021 19:46:40
#   Description : settings
#
# ================================================================

from pathlib import Path

# Pandas chunksize setting
chunksize = 1


# PDF parser setting
class Strategy():
    ocr_only = 'ocr_only'
    auto = 'auto'
    no_ocr = 'no_ocr'


def ocr_strategy(strategy: str) -> dict:
    return {'X-Tika-PDFOcrStrategy': strategy}


headers = {'X-Tika-OCRLanguage': 'deu'}
# if you have a slow machine, please set this even larger.
time = 200
request_opt = {'timeout': time}

# Output setting
save_txt = False

# Verbose setting
verbose = False

# Debug mode.
debug = False

# backend model settings
BASE_DIR = Path(__file__).parent
model_code_path = (BASE_DIR / '../../../model').resolve()
embeddings_downsampled_path = (BASE_DIR / '../../../models/ds-downsampled.vec').resolve()
embeddings_upsampled_path = (BASE_DIR / '../../../models/ds-upsampled-unprocessed.vec').resolve()
keyphrase_path = (
    BASE_DIR / '../../../keyphrase_extraction/keyphrases-v5.csv/').resolve()

embedding_linear_model_path = (
    BASE_DIR /
    '../../../models/imbalanced-ds-downsampled.bin-linear/').resolve()

# model used in the front-end
embedding_rbf_down_model_path = (
    BASE_DIR / '../../../models/imbalanced-ds-downsampled.bin-rbf/').resolve()
embedding_rbf_up_model_path = (
    BASE_DIR /
    '../../../models/imbalanced-ds-upsampled-unprocessed.bin-rbf').resolve()
keyphrase_model_path = (
    BASE_DIR /
    '../../../models/random-forest-keyphrases--keyphrases-v5.csv/').resolve()
