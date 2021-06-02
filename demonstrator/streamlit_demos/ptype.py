#! /usr/bin/env python
# coding=utf-8
# ================================================================
#   Copyright (C) 2021 * Ltd. All rights reserved.
#
#   Editor      : EMACS
#   File name   : ptype.py
#   Author      : YT
#   Created date: Mi Jun 02 2021 12:15:08
#   Description :
#
# ================================================================

import streamlit as st

# from streamlit_ace import st_ace
import sys
from pathlib import Path
import utils

sys.path.insert(0, Path('../../').resolve().as_posix())
from model.linear import WordEmbeddingSVMClassifier, WESEnsemble
from PIL import Image
model_path = Path('../../models/ds-downsampled-rbf/').resolve()
embeddings_path = Path('../../models/ds-downsampled.vec').resolve()
clf = WESEnsemble(classifier_dir=model_path, embeddings_path=embeddings_path)


def main():
    # front end parts of the web app
    image = Image.open('logo.png')
    st.image(image, use_column_width=True)
    html_temp = """
    <div style = "background-color:MediumSeaGreen;padding:15px">
    <h1 style ="color:black; text-align:center;"> NEP Demonstrator </h1>
    """
    # display the frontend
    st.markdown(html_temp, unsafe_allow_html=True)

    text = st.text_area('Text Input', utils.test_texts[0], height=500)

    # do the classification using our model
    if st.button('Classify'):
        result = [labels[2] for labels in clf.predict(text)]
        st.success(f'Text was classified as {result}')


if __name__ == '__main__':
    main()
