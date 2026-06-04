#! /usr/bin/env python
# coding=utf-8
# ================================================================
#   Copyright (C) 2021 * Ltd. All rights reserved.
#
#   Editor      : EMACS
#   File name   : text.py
#   Author      : Shulin Gao
#   Created date: Do Mai 27 2021 23:22:01
#   Description :
#
# ================================================================

import pandas as pd
import pathlib

# Doccano annotation jsonl file
json_file = "doccano-2019-deduplicated.jsonl"
text_lst_in = [
    """Gegenwärtig befindet sich eine Novelle des Energieleitungsbaurechts im
Gesetzgebungsverfahren. Nach der darin vorgesehen Änderung des & 18 des
Netzausbaubeschleunigungsgesetzes (NABEG) besteht die Möglichkeit, Leerrohre in das
Planfeststellungsverfahren von HGÜ-Vorhaben zu integrieren, wenn damit zu rechnen ist,
dass diese innerhalb von 15 Jahren nach Abschluss der Planfeststellung zur Durchführung
einer Stromleitung genutzt werden. Diese Regelung würde es ermöglichen, zusätzliche HGÜ-
Verbindungen raumverträglich durch die Erweiterung von bereits bestehenden
Erdkabelkorridoren zu realisieren. Es ist absehbar, dass diese Regelung Gesetzeskraft
erlangen wird.""",
    """Ich als Bürger stehe die- sem Vorhaben kritisch gegenüber, solange 
die Kosten nicht gleich auf alle Akteure verteilt werden. Solange energieintensive Unternehmen
 auf Kosten der Bürger entlastet werden, lehne ich diesen Netzausbau als überdimensioniert ab. """,
    """Dadurch wird die Flexibilisierung wieder möglich. Ferner fordere ich, dass sämtliche 
Stichleitungen zwischen NVP und Konverter als Erdkabel ausge- führt werden sollen. 6. 
Flexibilisierung des Netzverknüpfungsspunktes Die Bestimmung Netzverknüpfungspunktes „Osterath“ 
sollte weiter flexibilisiert werden. """
]


def get_text(file_path=json_file):
    df = pd.read_json(file_path, lines=True)
    return df['text']
