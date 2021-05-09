#! /usr/bin/env python
# coding=utf-8
# ================================================================
#   Copyright (C) 2021 * Ltd. All rights reserved.
#
#   Editor      : EMACS
#   File name   : settings.py
#   Author      : YT
#   Created date: So Mai 09 2021 19:46:40
#   Description :
#
# ================================================================

# Pandas chunksize setting
chunksize = 1

# PDF parser setting
ocr_strategy = 'auto'
headers = {'X-Tika-OCRLanguage': 'deu', 'X-Tika-PDFOcrStrategy': ocr_strategy}

# Output setting
save_txt = False

# Verbose setting
verbose = True

# Debug mode.
debug = False
