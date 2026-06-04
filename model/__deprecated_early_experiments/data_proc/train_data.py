#! /usr/bin/env python
# coding=utf-8
# ================================================================
#   Copyright (C) 2021 * Ltd. All rights reserved.
#
#   Editor      : EMACS
#   File name   : training_data_gen.py
#   Author      : Shulin Gao
#   Created date: So Mai 30 2021 19:29:30
#   Description :
#
# ================================================================

import pandas as pd
from pathlib import Path


def train_data_gen(df, category, unlabeled):
    data_folder = 'training_data'
    Path(data_folder).mkdir(parents=True, exist_ok=True)
    # get all sentences belonging to the 'category'
    df_category = df.loc[df['category'] == category, :].copy()
    df_category.loc[:, 'category'] = 1
    if not df_category.empty:
        # calculate its number = N
        N = df_category.shape[0]
        num_neg = round(N / 2)
        # get all sentences belonging to other categories except the unlabeled sentences
        df_others = df[(df['category'] != unlabeled)
                       & (df['category'] != category)]
        # calculate its number -- should be larger than N/2 (half of number of 'category')
        num_other_cats = df_others.shape[0]
        assert (num_other_cats > num_neg)
        # select randomized N/2 number of sentences belonging to other categories
        try:
            df_neg_other_cats = df_others.sample(n=num_neg)
        except ValueError:  # if the sample number larger than dataset.
            df_neg_other_cats = df_others
        df_neg_other_cats.loc[:, 'category'] = 0
        # select randomized N/2 number of sentences with unlabeled categories
        df_unlabeled = df[df['category'] == unlabeled]
        try:
            df_neg_unlabeled = df_unlabeled.sample(n=num_neg)
        except ValueError:
            df_neg_unlabeled = df_unlabeled
        df_neg_unlabeled.loc[:, 'category'] = 0
        # concat the DataFrames
        df_neg = pd.concat([df_category, df_neg_other_cats, df_neg_unlabeled])
        df_neg.drop('doc_id', axis=1, inplace=True)
        # assert (df_neg.shape[0] == N + 2 * num_neg)
        # save to csv file.
        df_neg.to_csv(f'{data_folder}/{category}.csv', index=False)
