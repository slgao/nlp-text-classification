#! /usr/bin/env python
# coding=utf-8
# ================================================================
#   Copyright (C) 2021 * Ltd. All rights reserved.
#
#   Editor      : EMACS
#   File name   : utils.py
#   Author      : Shulin Gao
#   Created date: Mi Jun 02 2021 14:23:06
#   Description :
#
# ================================================================
from pyngrok import ngrok

test_texts = [
    """Umspannwerkes durch die Fa. Tennet wurden weitere 25 ha Acker- und Waldflächen aus
der Land- und Forstwirtschaftlichen Nutzung entzogen.
Vor Netzausbauplanungen nach bisherigen Grundlagen müssen notwendige
und bereits festgeschriebene Klimaschutzziele als Grundlage zur Erstellung
von Netzentwicklungsplänen einbezogen und berücksichtigt werden !"""
]


def public_url():
    public_url = ngrok.connect('8501')
    return public_url


if __name__ == '__main__':
    p_url = public_url()
    print(p_url)
