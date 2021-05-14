import spacy
import json
import pandas as pd
import plac

from pathlib import Path
from tqdm import tqdm
from spacy.lang.de import German
from typing import TextIO

BANNED_SENTENCE_SPLITTERS = ('GW', "'", '"', '\n', '\r', '/', '\\')


def set_custom_sentence_boundary_rules(doc,
                                       banned_starts=BANNED_SENTENCE_SPLITTERS,
                                       banned_ends=BANNED_SENTENCE_SPLITTERS):
    """
    Prohibits the provided banned_start and banned_ends from being sentence starts and ends respectively.
    """

    for token in doc[:-1]:
        if token.text in banned_starts or not token.text.isalnum():
            doc[token.i].is_sent_start = False
        if token.text in banned_ends:
            doc[token.i + 1].is_sent_start = False
    return doc


def normalize_text(text: str) -> str:
    """Normalizes text. For now just stripping."""
    return text.strip()


def export_text(nlp: German, id: str, origin: str, text: str, f: TextIO):
    text = normalize_text(text)
    doc = nlp(text)
    # add a sequence annotation for each detected sentence
    labels = [[s.start_char, s.end_char, "SENTENCE"] for s in doc.sents if s.root.pos_ in ['VERB', 'AUX']]

    # export in doccano JSONL format
    json_string = json.dumps(dict(
        id=id,
        origin=origin,
        text=text,
        label=labels,
    ))
    print(json_string, file=f)


def export_frame(df: pd.DataFrame, f: TextIO):
    # load nlp
    nlp = spacy.load('de_core_news_md', disable=["ner"])
    nlp.add_pipe(set_custom_sentence_boundary_rules, before="parser")

    # export each row's text
    for _, row in tqdm(df.iterrows(), total=len(df)):
        if not pd.isna(row.web_text):
            export_text(nlp, row.id, 'web', row.web_text, f)

        if not pd.isna(row.pdf_text):
            for i, text in enumerate(row.pdf_text.split(':__DOCUMENT_SEPARATOR__:')):
                export_text(nlp, row.id, f'pdf_{i + 1}', text, f)


@plac.annotations(
    input_file=('path to input csv file to export text from', 'positional', None, Path),
    output_file=('path to file to export doccano dataset to', 'positional', None, Path),
)
def main(input_file: Path, output_file: Path):
    """
    Reads all texts (web_text and pdf_text columns) from the input_file, outputs
    them as documents with sentences tagged (sequence labeling) as expected by doccano.
    """
    # load frame
    df = pd.read_csv(input_file)

    # export
    output_file.parent.mkdir(exist_ok=True, parents=True)
    with open(output_file, 'w', encoding='utf-8') as f:
        export_frame(df, f)


if __name__ == '__main__':
    plac.call(main)
