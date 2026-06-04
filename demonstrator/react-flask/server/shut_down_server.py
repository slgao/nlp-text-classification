#! /usr/bin/env python
# coding=utf-8
# ================================================================
#   Copyright (C) 2021 * Ltd. All rights reserved.
#
#   Editor      : EMACS
#   File name   : shut_down_server.py
#   Author      : Shulin Gao
#   Created date: Mi Jun 16 2021 15:36:03
#   Description :
#
# ================================================================

import psutil
import requests


def get_tika_proc():
    # dirty
    localhost = 'localhost'
    port = '9998'
    for proc in psutil.process_iter():
        cmdline = proc.cmdline()
        if localhost in cmdline and port in cmdline:
            return proc


def shut_proc(proc):
    proc.kill()


if __name__ == '__main__':
    requests.post('http://127.0.0.1:5000/shutdown')
