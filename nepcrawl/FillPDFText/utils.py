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

from random import randint

import pandas as pd
from pathlib import Path


def get_csv_files(path):
    return Path(path).glob('nep-*.csv')


def needs_header(f_path: Path):
    if f_path.is_file():
        return False
    else:
        return True


def get_checkpoint(f_path: Path):
    """this function returns rows to skip

    :param f_path: Path of the crawled csv file
    :returns: rows to skip

    """
    # if file does not exist, return 0
    if not f_path.is_file():
        return 0
    else:
        df_temp = pd.read_csv(f_path.as_posix(), usecols=['id'])
        return df_temp.shape[0] + 1  # plus the header row


def total_num_opinions(f_path: Path):
    df_temp = pd.read_csv(f_path.as_posix(), usecols=['id'])
    return df_temp.shape[0]


def initial_value_progressbar(num_op, rows_skip):
    if rows_skip == 0:
        return 0
    else:
        return (rows_skip - 1)


def good_quality_text(content: str):
    """this function checks the quality of the returned content

    :param content: string content extracted from PDF
    :returns: Boole value

    """
    # get length of the content
    l = len(content)
    # select several random characters
    num_checks = 20
    positions = [randint(0, l - 1) for n in range(num_checks)]
    # check whether the character is normal alphabets
    # if there is at least one unicode starting with 'f0', for example '\uf0ab',
    # mark the text quality as bad.
    import ipdb
    ipdb.set_trace()
    for p in positions:
        if ord(content[p]) >= ord('\uf000'):
            return False
    return True
