#! /usr/bin/env python
# coding=utf-8
# ================================================================
#   Copyright (C) 2021 * Ltd. All rights reserved.
#
#   Editor      : EMACS
#   File name   : read_PDF.py
#   Author      : YT
#   Created date: So Apr 25 2021 16:49:58
#   Description : This file fills textual contents from PDF to csv files.
#
# ================================================================

import pandas as pd
import tika
from extractor import extract_text
from settings import chunksize, verbose
from tika import parser
from utils import get_csv_files

from nepcrawl.settings import VAR_DIR


def fill_pdf_text():
    # Start tika server.
    tika.initVM()
    # Get all csv files.
    csv_files = get_csv_files(VAR_DIR)
    # Iterate crawled csv file. - (separated by year)
    for csv_f in csv_files:
        header = True
        # TODO: checkpoint function should be setup here.
        for chunk in pd.read_csv(csv_f.as_posix(), chunksize=chunksize):
            chunk['pdf_text'].fillna('', inplace=True)
            for row in chunk.itertuples():
                # check if there is PDF for the row selected.
                if not pd.isnull(row.pdf_location):
                    if verbose:
                        print(f'Extracting text from {row.pdf_location}...')
                    # extract text from PDF documents
                    pdf_locations = [
                        VAR_DIR.joinpath(l)
                        for l in row.pdf_location.split('|')
                    ]
                    content = extract_text(pdf_locations)
                    # fill table with the extracted text and save to new csv file.
                    if content:
                        chunk.at[row.Index, 'pdf_text'] = content
                    if verbose:
                        print(f'Extraction from {row.pdf_location} finished!')
            # save chunk back to csv file
            chunk.to_csv(
                VAR_DIR.joinpath(f'_{csv_f.stem}' + '_filled.csv'),
                header=header,
                mode='a')
            header = False


if __name__ == '__main__':
    fill_pdf_text()
