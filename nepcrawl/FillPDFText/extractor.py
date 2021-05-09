#! /usr/bin/env python
# coding=utf-8
# ================================================================
#   Copyright (C) 2021 * Ltd. All rights reserved.
#
#   Editor      : EMACS
#   File name   : extractor.py
#   Author      : YT
#   Created date: So Mai 09 2021 20:07:24
#   Description : This file contains function to extract text from PDF files.
#
# ================================================================

from pathlib import Path
from tika import parser

from settings import debug, headers, save_txt


def extract_text(pdf_location):
    # TODO: make it work with multiple pdf locations.
    if debug:
        return 'test'
    try:
        parsed = parser.from_file(pdf_location.as_posix(), headers=headers)
    except FileNotFoundError:
        print("File not found")
        return ''
    if save_txt:
        res_folder = './plain_text_out'
        Path(res_folder).mkdir(parents=True, exist_ok=True)
        with open(Path(res_folder).joinpath(f'{pdf_location.stem}.txt'),
                  'w') as txt_file:
            txt_file.write(parsed['content'])
        return ''
    else:
        return parsed['content']
