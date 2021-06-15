#!/usr/bin/env python
# coding: utf-8

# Preprocess Annotations for Peer Review

import configparser
import json
import os
import shutil
import uuid
from pathlib import Path
from time import localtime, strftime

import pandas as pd
import syntok.segmenter as segmenter
from htmllaundry import strip_markup

# General folder structure for the annotation process inputs and outputs
SENTENCE_SEQUENCE_LABELING_INPUT = "sentence_sequence_labeling/input"
SENTENCE_SEQUENCE_LABELING_OUTPUT = "sentence_sequence_labeling/output"
PEERREVIEW_INPUT = "peerreview/input"
PEERREVIEW_OUTPUT = "peerreview/output"
SENTENCE_CLASSIFICATION_INPUT = "sentence_classification/input"
SENTENCE_CLASSIFICATION_OUTPUT = "sentence_classification/output"
CURATED_DATASET_OUTPUT = "curated_dataset/"
OUTPUT_FOLDERS = [
    SENTENCE_CLASSIFICATION_INPUT,
    SENTENCE_CLASSIFICATION_OUTPUT,
    SENTENCE_SEQUENCE_LABELING_INPUT,
    SENTENCE_SEQUENCE_LABELING_OUTPUT,
    PEERREVIEW_INPUT,
    PEERREVIEW_OUTPUT,
    CURATED_DATASET_OUTPUT,
]
SENTENCE_CLASSIFICATION_INPUT_FILENAME = "sentence_classification.jsonl"
CURATED_DATASET_FILENAME = "curated.csv"

# Annotation process configuration file keys
PROCESS_ID_KEY = "annotation_process_id"
CREATED_AT_KEY = "created_at"
ROOT_KEY = "root"

# Parse tika input
DOC_ID_KEY = "id"
IS_PDF_KEY = "pdf_text"
IS_WEB_KEY = "web_text"
METADATA_COLUMNS = [
    DOC_ID_KEY,
    "date",
    "author",
    "is_org",
    "is_onep",
    "pdf_url",
    "pdf_location",
    "keyword_Trassenverlauf",
    "keyword_Energiepolitik_Energiewende",
    "keyword_Dezentrale_Erzeugung",
    "keyword_Erdkabel",
    "keyword_Erneubare_Energien",
    "keyword_Gesundheit_Elektromagn_Felder",
    "keyword_Naturschutz",
    "keyword_Technologien",
    "keyword_Wirtschaftliche_Folgen",
    "keyword_Speicher",
    "keyword_Methodik",
    "keyword_Beteiligungsverfahren",
    "is_ocr",
]
DATA_COLUMNS = [DOC_ID_KEY, IS_PDF_KEY, IS_WEB_KEY]

# Column to store labels for sequence labeling or text classification
LABEL_KEY = "label"
# Column to store documents as plain text
TEXT_KEY = "data"
# Column to store sentences
SENTENCE_KEY = "sentence"
# Column to keep paragraph order
PARAGRAPH_NR_KEY = "paragraph_nr"
# Column to keep sentence order
SENTENCE_NR_KEY = "sentence_nr"

# Column to specify text source type
SOURCE_KEY = "source"
IS_PDF_VALUE = "pdf"
IS_WEB_VALUE = "web"

# Negative sentence classification label
SENTENCE_DEFAULT_LABEL = "SENTENCE"

# Identify paragraphs again after manual sentence sequence labeling
PARAGRAPH_SEPARATOR = "\n\n"

# DOCCANO label colors
GREEN = "#4CAF50"  # positive label
RED = "#F44336"  # negative label
BLACK = "#ffffff"  # text color


def separate_metadata_columns(nep_year_df):
    """Separates the text data columns from the metadata columns to have
    a less redundant data scheme. Use the DOC_ID_KEY to undo the separation."""
    metadata = nep_year_df[METADATA_COLUMNS].copy()
    data = nep_year_df[DATA_COLUMNS].copy()
    return metadata, data


def convert_pdf_and_web_to_plain_text(nep_year_data_df):
    """Convert a dataframe with separate columns for pdf text and web text
    to a dataframe with one plain text column which contains both types of text
    and the text types can still be distinguished by a new SOURCE_KEY column.
    Apply preprocessing to the source texts if required."""
    # preprocess pdf texts
    pdf_rows = nep_year_data_df[nep_year_data_df.pdf_text.notnull()].copy()
    pdf_rows[TEXT_KEY] = pdf_rows.pdf_text.apply(pdf_to_text)
    pdf_rows.drop(columns=[IS_WEB_KEY, IS_PDF_KEY], axis=1, inplace=True)
    pdf_rows[SOURCE_KEY] = IS_PDF_VALUE

    # preprocess web texts
    web_rows = nep_year_data_df[nep_year_data_df.web_text.notnull()].copy()
    web_rows[TEXT_KEY] = web_rows.web_text.apply(web_to_text)
    web_rows.drop(columns=[IS_WEB_KEY, IS_PDF_KEY], axis=1, inplace=True)
    web_rows[SOURCE_KEY] = IS_WEB_VALUE

    # combine columns for pdf and web
    text_df = pdf_rows.append(web_rows)
    return text_df


def web_to_text(web_text):
    """Extract plain text from web text."""
    text = strip_markup(web_text)
    return text


def pdf_to_text(pdf_text):
    """Extract plain text from pdf text."""
    text = pdf_text.replace(":__DOCUMENT_SEPARATOR__:", "\n")
    return text


def sentencization(text):
    """Return list of sentences for a document.

    The segmenter does also clean the data by removing spaces
    """
    sentences = []
    par_nr = 0
    for paragraph in segmenter.process(text):
        sen_nr = 0
        for sentence in paragraph:
            sentence = " ".join([token.value for token in sentence]).strip()
            if sentence != "":
                sentences.append(
                    {
                        SENTENCE_KEY: sentence,
                        PARAGRAPH_NR_KEY: par_nr,
                        SENTENCE_NR_KEY: sen_nr,
                    }
                )
                sen_nr += 1
        if sen_nr > 0:
            par_nr += 1

    return sentences


def sentencize_dataframe(text_df):
    """Convert a dataframe with a document in each row to a dataframe
    with one single sentence in a row by applying a sentencization
    algorithm on the given documents."""
    temporary_sentences_key = "sentences"
    text_df[temporary_sentences_key] = text_df[TEXT_KEY].apply(sentencization)
    text_df = text_df.explode(temporary_sentences_key)
    text_df[[SENTENCE_KEY, PARAGRAPH_NR_KEY, SENTENCE_NR_KEY]] = text_df[
        temporary_sentences_key
    ].apply(pd.Series)
    text_df.drop(columns=[temporary_sentences_key, TEXT_KEY], inplace=True)
    return text_df


def sentences_to_sequence_labeling(sents_df):
    """Convert sentence dataframe to injest sentences to doccano as sequence labeling task."""
    seqlab = []
    for (doc_id, source), doc in sents_df.groupby([DOC_ID_KEY, SOURCE_KEY]):
        text = ""
        labels = []
        for par_nr in range(int(doc[PARAGRAPH_NR_KEY].max()) + 1):
            par_slice = doc[doc[PARAGRAPH_NR_KEY] == par_nr]
            for sen_nr in range(int(par_slice[SENTENCE_NR_KEY].max()) + 1):
                sentence = par_slice[par_slice[SENTENCE_NR_KEY] == sen_nr][
                    SENTENCE_KEY
                ].str.cat()
                sen_begin = len(text)
                text += sentence
                sen_end = len(text)
                labels.append([sen_begin, sen_end, SENTENCE_DEFAULT_LABEL])
            text += PARAGRAPH_SEPARATOR
        seqlab.append(
            pd.Series(
                {
                    DOC_ID_KEY: doc_id,
                    SOURCE_KEY: source,
                    LABEL_KEY: labels,
                    TEXT_KEY: text,
                }
            )
        )
    seqlab_df = pd.DataFrame(seqlab)
    return seqlab_df


def sentences_to_text_classification(sents_df, default_label):
    """Convert sentence dataframe to injest sentences to doccano as text classification task."""
    texcla_df = sents_df.rename(columns={SENTENCE_KEY: TEXT_KEY})
    texcla_df[LABEL_KEY] = default_label
    return texcla_df


def get_sentence(label, doc):
    """
    Extract one sentence from the boundaries specified of one annotation label.
    """
    start, end, tag = label
    sentence = doc[start:end]
    return sentence


def set_label(doc_id, label_id, data, new_tag):
    """
    Set a new tag for given doc_id and label_id.
    """
    data.iloc[doc_id][LABEL_KEY][label_id][2] = new_tag


def get_label(doc_id, label_id, data):
    """
    Get the tag for given doc_id and label_id.
    """
    return data.iloc[doc_id][LABEL_KEY][label_id][2]


def sequence_labeling_to_sentences(seqlab_df):
    """
    Create a DataFrame of all annotated sentences in the input annotation dataframe.
    Store the sentences together with document id, label id and tag.
    """
    sents = []
    for _, doc in seqlab_df.iterrows():
        doc_id = doc[DOC_ID_KEY]
        doc_text = doc[TEXT_KEY]
        par_nr = 0
        sen_nr = 0
        for label in doc[LABEL_KEY]:
            sentence = get_sentence(label, doc_text)
            _, sen_end, tag = label
            sents.append([doc_id, sentence, tag, par_nr, sen_nr])
            # check if paragraph ends
            if (
                doc_text[sen_end : sen_end + len(PARAGRAPH_SEPARATOR)]
                == PARAGRAPH_SEPARATOR
            ):
                par_nr += 1
                sen_nr = 0
            sen_nr += 1
    sents_df = pd.DataFrame(
        sents,
        columns=[DOC_ID_KEY, TEXT_KEY, LABEL_KEY, PARAGRAPH_NR_KEY, SENTENCE_NR_KEY],
    )
    return sents_df


def write_config_file(path, created_at, pid, root):
    """Write a config file for one annotation process."""
    config = configparser.ConfigParser()
    config_default = config["DEFAULT"]
    config_default[PROCESS_ID_KEY] = pid
    config_default[CREATED_AT_KEY] = created_at
    config_default[ROOT_KEY] = root
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as configfile:
        config.write(configfile)


def format_text_classification_label(label, shortkey, bc_color, text_color):
    """To import labels to doccano."""
    class_label = {
        "text": label,
        "suffix_key": shortkey,
        "background_color": bc_color,
        "text_color": text_color,
    }
    return class_label


def get_text_classification_labels(
    positive_class, negative_class=SENTENCE_DEFAULT_LABEL
):
    """Format text classification labels to import labels to doccano."""
    positive_label = format_text_classification_label(positive_class, "c", GREEN, BLACK)
    negative_label = format_text_classification_label(negative_class, "s", RED, BLACK)
    return [negative_label, positive_label]


def drop_annotated_sentences(all_sentences, annotated_sentences):
    """Remove sentences from all_sentences dataframe that are contained in
    annotated_sentences dataframe. Useful to get negative sentences."""
    matched = all_sentences.merge(
        annotated_sentences,
        how="left",
        on=[DOC_ID_KEY, PARAGRAPH_NR_KEY, SENTENCE_NR_KEY],
        suffixes=("", "_right"),
        indicator=True,
    )
    dropped = matched[matched["_merge"] == "left_only"][
        list(all_sentences.columns)
    ].copy()
    return dropped


class AnnotationProcess(object):
    def __init__(self, pid, created_at, config_path, root_relpath):
        self.pid = pid
        self.created_at = created_at
        self.config_path = config_path
        self.root_relpath = root_relpath
        self.root = str(Path(os.path.join(Path(config_path).parent, root_relpath)))
        self.initialize_output_folder_structure()

    def initialize_output_folder_structure(self):
        """Make input and output directories for the annotation process."""
        output_paths = self.get_output_paths()
        for path in output_paths:
            try:
                os.makedirs(path)
            except FileExistsError:
                pass

    @classmethod
    def from_scratch(cls, output_root="./history"):
        """Factory method to create a annotation process."""
        pid = str(uuid.uuid4().hex)
        created_at = strftime("%Y-%m-%d-%H-%M-%S", localtime())
        default_config_path = os.path.join(output_root, created_at)
        config_path = os.path.join(default_config_path, "config.ini")
        root_relpath = os.path.relpath(output_root, default_config_path)
        write_config_file(config_path, created_at, pid, root_relpath)
        return cls(pid, created_at, config_path, root_relpath)

    @classmethod
    def from_config_file(cls, path):
        """Factory method to load a annotation process from config file."""
        config = configparser.ConfigParser()
        config.read(path)
        config_default = config["DEFAULT"]
        pid = config_default[PROCESS_ID_KEY]
        created_at = config_default[CREATED_AT_KEY]
        root = config_default[ROOT_KEY]
        return cls(pid, created_at, path, root)

    def get_output_path(self, folder):
        """Get concrete output path for this annotation process from a
        general path."""
        return os.path.join(self.root, self.created_at, self.pid, folder)

    def get_output_paths(self):
        """Get concrete output paths for this annotation process."""
        output_paths = []
        for folder in OUTPUT_FOLDERS:
            output_paths.append(self.get_output_path(folder))
        return output_paths

    def start_sentence_sequence_labeling(self, tika_input_file):
        """Initialize the first step of the annotation process.
        For a given tika file we get a jsonl file that can be directly
        ingested in doccano to manually correct the sentencized
        documents. Injest the file in a doccano sequence labeling task."""
        output = self.get_output_path(SENTENCE_SEQUENCE_LABELING_INPUT)
        input_df = pd.read_csv(tika_input_file)
        meta_df, data_df = separate_metadata_columns(input_df)
        text_df = convert_pdf_and_web_to_plain_text(data_df)
        sents_df = sentencize_dataframe(text_df)
        seqlab_df = sentences_to_sequence_labeling(sents_df)
        seqlab_df.to_json(
            os.path.join(output, "sentence_sequence_labeling_input.jsonl"),
            orient="records",
            lines=True,
        )
        return seqlab_df

    def start_sentence_classification(self, categories):
        """Initialize the second step of the annotation process.
        For a given sequence labeling file we get a jsonl file that can be directly
        ingested in doccano to annotate sentences.
        Injest the file in a doccano text classification task."""
        input_folder = self.get_output_path(SENTENCE_SEQUENCE_LABELING_OUTPUT)
        input_files = os.listdir(input_folder)
        assert (
            len(input_files) == 1
        ), "Expecting exactly one sequence labeling output file"
        sequence_labeling_output_file = os.path.join(input_folder, input_files[0])
        seqlab_df = pd.read_json(
            sequence_labeling_output_file, orient="records", lines=True
        )
        sents_df = sequence_labeling_to_sentences(seqlab_df)
        texcla_df = sentences_to_text_classification(
            sents_df, default_label=SENTENCE_DEFAULT_LABEL
        )
        texcla_df.to_json(
            os.path.join(
                self.get_output_path(SENTENCE_CLASSIFICATION_INPUT),
                SENTENCE_CLASSIFICATION_INPUT_FILENAME,
            ),
            orient="records",
            lines=True,
        )
        for category in categories:
            category = str(category).upper()
            category_labels = get_text_classification_labels(category)
            category_labels_str = json.dumps(category_labels)
            with open(
                os.path.join(
                    self.get_output_path(SENTENCE_CLASSIFICATION_INPUT),
                    f"labels_{category}.json",
                ),
                "w",
            ) as category_labels_file:
                category_labels_file.write(category_labels_str)
        return texcla_df

    def start_peer_review(self):
        """Initialize the third step of the annotation process.
        For each given text classification file we get a jsonl file that can be directly
        ingested in doccano to peer review annotated sentences.
        Injest the file in a doccano text classification task."""
        input_folder = self.get_output_path(SENTENCE_CLASSIFICATION_OUTPUT)
        input_files = os.listdir(input_folder)
        assert (
            len(input_files) >= 1
        ), "Expecting at least one sentence classification output file"
        output_folder = self.get_output_path(PEERREVIEW_INPUT)
        for filename in input_files:
            text_classification_output_file = os.path.join(input_folder, filename)
            if os.path.isfile(text_classification_output_file):
                shutil.copy(text_classification_output_file, output_folder)

    def create_curated_dataset(self):
        """Initialize the fourth step of the annotation process.
        For given peer reviewed text classification files we get one
        csv file which contains the curated dataset."""
        input_folder = self.get_output_path(PEERREVIEW_OUTPUT)
        input_files = os.listdir(input_folder)
        assert len(input_files) >= 1, "Expecting at least one peer review output file"
        all_sentences_df = pd.read_json(
            os.path.join(
                self.get_output_path(SENTENCE_CLASSIFICATION_INPUT),
                SENTENCE_CLASSIFICATION_INPUT_FILENAME,
            ),
            orient="records",
            lines=True,
        )
        curated_df = pd.DataFrame(columns=all_sentences_df.columns)
        for filename in input_files:
            peerreview_output_file = os.path.join(input_folder, filename)
            if os.path.isfile(peerreview_output_file):
                peerrev_df = pd.read_json(
                    peerreview_output_file, orient="records", lines=True
                )
                annotations_df = peerrev_df[
                    peerrev_df[LABEL_KEY] != SENTENCE_DEFAULT_LABEL
                ].copy()
                curated_df = curated_df.append(annotations_df)
                all_sentences_df = drop_annotated_sentences(
                    all_sentences_df, annotations_df
                )
        negative_sentences_df = all_sentences_df
        curated_df = curated_df.append(negative_sentences_df)
        curated_df[[DOC_ID_KEY, TEXT_KEY, LABEL_KEY]].to_csv(
            os.path.join(
                self.get_output_path(CURATED_DATASET_OUTPUT), CURATED_DATASET_FILENAME
            ),
            index=False,
        )
        return curated_df
