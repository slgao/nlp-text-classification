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
