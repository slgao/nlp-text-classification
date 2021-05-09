#! /usr/bin/env python
# coding=utf-8
# ================================================================
#   Copyright (C) 2021 * Ltd. All rights reserved.
#
#   Editor      : EMACS
#   File name   : utils.py
#   Author      : YT
#   Created date: So Mai 09 2021 19:33:34
#   Description :
#
# ================================================================

from pathlib import Path


def get_csv_files(path):
    return Path(path).glob('nep-*.csv')
