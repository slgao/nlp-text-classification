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

from settings import Strategy, debug, headers, ocr_strategy, request_opt
from tika import parser
from utils import good_quality_text


def extract_text(pdf_locations):
    contents = []
    is_ocr = None
    for p_l in pdf_locations:
        if debug:
            contents.append('test')
            continue
        try:
            headers.update(ocr_strategy(Strategy.no_ocr))
            parsed = parser.from_file(p_l.as_posix(), headers=headers)
            is_ocr = False
            if parsed['content'] is not None:
                # check content quality.
                quality_good = good_quality_text(parsed['content'])
                if not quality_good:
                    # for those of extractions which don't meet requirements.
                    # use ocr solution.
                    headers.update(ocr_strategy(Strategy.ocr_only))
                    parsed = parse_file(p_l, headers)
                    is_ocr = True
            # the pdf:hasMarkedContent is not always correct, so it should not
            # be a metric to determine whether the PDF is machine created or scanned.
            # if no content retrieved, ocr is needed.
            elif parsed['content'] is None:
                headers.update(ocr_strategy(Strategy.ocr_only))
                parsed = parse_file(p_l, headers)
                is_ocr = True

        except FileNotFoundError:
            print(f"File {p_l.as_posix()} not found")
            contents.append('')
            continue
        if parsed['content'] is not None:
            contents.append(parsed['content'])
    # Joing with a *very unique* separator
    return ':__DOCUMENT_SEPARATOR__:'.join(contents), is_ocr


def parse_file(pdf_file, headers):
    """this function parse the PDF file and return metadata and content

    :param pdf_file: pdf_file location
    :param headers: header flag for tika interface
    :returns: parsed metadata and content

    """
    return parser.from_file(
        pdf_file.as_posix(), headers=headers, requestOptions=request_opt)
