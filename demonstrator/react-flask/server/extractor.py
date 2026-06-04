#! /usr/bin/env python
# coding=utf-8
# ================================================================
#   Copyright (C) 2021 * Ltd. All rights reserved.
#
#   Editor      : EMACS
#   File name   : extractor.py
#   Author      : Shulin Gao
#   Created date: So Mai 09 2021 20:07:24
#   Description : This file contains function to extract text from PDF files.
#
# ================================================================

from random import randint

from tika import parser

from settings import Strategy, debug, headers, ocr_strategy, request_opt


def parse_file(pdf_file, headers):
    """this function parse the PDF file and return metadata and content

    :param pdf_file: pdf_file location
    :param headers: header flag for tika interface
    :returns: parsed metadata and content

    """
    return parser.from_file(pdf_file.as_posix(),
                            headers=headers,
                            requestOptions=request_opt)


def good_quality_text(metadata, content: str):
    """this function checks the quality of the returned content

    :param metadata: metadata retrieved from PDF parser
    :param content: string content extracted from PDF
    :returns: Boolean value

    """
    # get length of the content
    l_c = len(content)
    # select several random characters
    num_checks = 20
    positions = [randint(0, l_c - 1) for n in range(num_checks)]
    # check whether the character is normal alphabets
    # if there is at least one unicode starting with 'f0', for example
    # '\uf0ab', mark the text quality as bad.
    for p in positions:
        if ord(content[p]) >= ord('\uf000'):
            return False
    # Check on those PDFs which have mixed texts and scanned images.
    # Here the metadata comes into play.
    # calculate an average char number for one page.
    avg_char_num = get_avg_char_num(metadata)
    # do force ocr recognition if the average char number smaller than 1000,
    # accroding to statistics, the average number of chars on a normal A4 page
    # with 12-14 fonts is around 1800.
    if avg_char_num < 1000:
        return False
    return True


def get_avg_char_num(metadata):
    """this function calculate an average number of chars from PDF parser metadata

    :param metadata: metadata retrieved from PDF parser
    :returns: average number of chars for one PDF page

    """
    if metadata.get('xmpTPg:NPages') is None:
        return 0
    num_pages = int(metadata.get('xmpTPg:NPages'))

    chars_per_page = []
    if num_pages == 1:
        return int(metadata.get('pdf:charsPerPage'))
    else:
        chars_per_page = [int(c) for c in metadata.get('pdf:charsPerPage')]
        # remove the last page, calculate the average
        return round(sum(chars_per_page[:-1]) / (num_pages - 1))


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
                # check content quality. Balance computational cost and accuracy
                quality_good = good_quality_text(parsed['metadata'],
                                                 parsed['content'])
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
