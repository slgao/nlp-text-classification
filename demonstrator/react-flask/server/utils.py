#! /usr/bin/env python
# coding=utf-8
# ================================================================
#   Copyright (C) 2021 * Ltd. All rights reserved.
#
#   Editor      : EMACS
#   File name   : utils.py
#   Author      : YT
#   Created date: Mi Jun 02 2021 14:23:06
#   Description :
#
# ================================================================

test_texts = [
    """Umspannwerkes durch die Fa. Tennet wurden weitere 25 ha Acker- und Waldflächen aus
der Land- und Forstwirtschaftlichen Nutzung entzogen.
Vor Netzausbauplanungen nach bisherigen Grundlagen müssen notwendige
und bereits festgeschriebene Klimaschutzziele als Grundlage zur Erstellung
von Netzentwicklungsplänen einbezogen und berücksichtigt werden !"""
]


# Demonstration purpose.
def read_txt():
    with open('data.txt', 'r') as file:
        data = file.read().replace('\n', '   ')
    return data
