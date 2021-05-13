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
from settings import (Strategy, debug, headers, ocr_strategy, request_opt,
                      save_txt)
from tika import parser


def extract_text(pdf_locations):
    contents = []
    for p_l in pdf_locations:
        if debug:
            contents.append('test')
            continue
        try:
            headers.update(ocr_strategy(Strategy.no_ocr))
            parsed = parser.from_file(p_l.as_posix(), headers=headers)
            # if the ocr is needed.
            if parsed['metadata'].get('pdf:hasMarkedContent') == 'false':
                headers.update(ocr_strategy(Strategy.ocr_only))
                parsed = parser.from_file(
                    p_l.as_posix(),
                    headers=headers,
                    requestOptions=request_opt)
            # the hasMarkedContent is not always correct.
            else:
                # if the parser detects the PDF is a machine created one,
                # but has no content retrieved, use ocr.
                if parsed['content'] is not None:
                    headers.update(ocr_strategy(Strategy.ocr_only))
                    parsed = parser.from_file(
                        p_l.as_posix(),
                        headers=headers,
                        requestOptions=request_opt)
        except FileNotFoundError:
            print(f"File {p_l.as_posix()} not found")
            contents.append('')
            continue
        if save_txt:
            if parsed['content'] is not None:
                res_folder = './plain_text_out'
                Path(res_folder).mkdir(parents=True, exist_ok=True)
                with open(Path(res_folder).joinpath(f'{p_l.stem}.txt'),
                          'w') as txt_file:
                    txt_file.write(parsed['content'])
                contents.append('')
        else:
            if parsed['content'] is not None:
                contents.append(parsed['content'])
    # Joing with a *very unique* separator
    return ':__DOCUMENT_SEPARATOR__:'.join(contents)
