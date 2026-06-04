#! /usr/bin/env python
# coding=utf-8
# ================================================================
#   Copyright (C) 2021 * Ltd. All rights reserved.
#
#   Editor      : EMACS
#   File name   : read_PDF.py
#   Author      : Shulin Gao
#   Created date: So Apr 25 2021 16:49:58
#   Description : This file fills textual contents from PDF to csv files.
#
# ================================================================

import pandas as pd
import tika
from extractor import extract_text
from settings import chunksize, verbose
from tika import parser
from tqdm import tqdm
from utils import (get_checkpoint, get_csv_files, initial_value_progressbar,
                   needs_header, total_num_opinions)

from nepcrawl.settings import VAR_DIR


def fill_pdf_text():
    # Start tika server.
    tika.initVM()
    # Get all csv files.
    csv_files = get_csv_files(VAR_DIR)
    # Iterate crawled csv file. - (separated by year)
    for csv_f in csv_files:
        if verbose:
            print(f'Start filling text to {csv_f.name}...')
        csv_f_filled_basename = f'_{csv_f.stem}' + '_filled.csv'
        csv_f_filled_abs = VAR_DIR.joinpath(csv_f_filled_basename)
        # if file exists, no header needs to be created.
        header = needs_header(csv_f_filled_abs)
        # checkpoint function.
        rows_skip = get_checkpoint(csv_f_filled_abs)
        # get total opinions numbers in order to show progress bar.
        total_num_op = total_num_opinions(csv_f)
        init_val = initial_value_progressbar(total_num_op, rows_skip)
        with tqdm(
                desc='Progress', initial=init_val,
                total=total_num_op) as progress:
            for chunk in pd.read_csv(
                    csv_f.as_posix(),
                    chunksize=chunksize,
                    skiprows=range(1, rows_skip)):
                chunk['pdf_text'].fillna('', inplace=True)
                chunk['is_ocr'] = None
                for row in chunk.itertuples():
                    # check if there is PDF for the row selected.
                    if not pd.isnull(row.pdf_location):
                        if verbose:
                            print(
                                f'Extracting text from {row.pdf_location}...')
                        # extract text from PDF documents
                        pdf_locations = [
                            VAR_DIR.joinpath(l)
                            for l in row.pdf_location.split('|')
                        ]
                        content, is_ocr = extract_text(pdf_locations)
                        # fill table with the extracted text and save to new csv file.
                        if content:
                            chunk.at[row.Index, 'pdf_text'] = content
                            chunk.at[row.Index, 'is_ocr'] = is_ocr
                        if verbose:
                            print(
                                f'Extraction from {row.pdf_location} finished!'
                            )
                    progress.update(1)
                # save chunk back to csv file
                chunk.to_csv(
                    csv_f_filled_abs, header=header, mode='a', index=False)
                header = False
            if verbose:
                print(f'Finished filling text to {csv_f.name}')


if __name__ == '__main__':
    fill_pdf_text()
