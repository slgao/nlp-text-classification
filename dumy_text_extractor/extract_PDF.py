#! /usr/bin/env python
# coding=utf-8
# ================================================================
#   Copyright (C) 2021 * Ltd. All rights reserved.
#
#   Editor      : EMACS
#   File name   : read_PDF.py
#   Author      : slgao
#   Created date: So Apr 25 2021 16:49:58
#   Description :
#
# ================================================================

import os
from pathlib import Path
import tika
tika.initVM()
from tika import parser
from tika import detector


scanned = True  # False
machine_created_folder = "machine_created"
scanned_folder = "scanned"
res_folder = "./plain_text_out"
headers = {"X-Tika-OCRLanguage": "deu", "X-Tika-PDFOcrStrategy": "ocr_only"}
if scanned:
    folder = scanned_folder
    f_name = "stadt_roedental"
else:
    folder = machine_created_folder
    f_name = "bi-allianz"
f_path = f'./PDFs/{folder}/{f_name}.pdf'
if not scanned:
    parsed = parser.from_file(f_path)
else:
    parsed = parser.from_file(f_path, headers=headers)
print(parsed["metadata"])

Path(res_folder).mkdir(parents=True, exist_ok=True)
with open(os.path.join(res_folder, f"{f_name}.txt"), "w") as txt_file:
    txt_file.write(parsed["content"])
