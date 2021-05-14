import pandas as pd
import argparse


def get_sentence(label, doc):
    """
    Extract one sentence from the boundaries specified of one annotation label.
    """
    start, end, _ = label
    sentence = doc[start:end]
    return sentence


def remove_labels_of_one_doc_by_index(data, doc_index, label_indices, label_key):
    for idx in sorted(label_indices, reverse=True):
        del data.iloc[doc_index][label_key][idx]


def main(input_file, text_key, label_key, output_file):
    annotations_before = pd.read_json(input_file, lines=True)

    sentences_list = []
    for doc_id, doc in annotations_before.iterrows():
        for label_id, label in enumerate(doc[label_key]):
            sentence = get_sentence(label, doc[text_key])
            sentences_list.append([doc_id, sentence, label_id])

    sentences = pd.DataFrame(sentences_list, columns=["doc_id", "sentence", "label_id"])
    duplicates = sentences[sentences.duplicated(subset=["sentence"], keep="first")]

    annotations_without_duplicates = annotations_before.copy()

    for doc_id, label_indices in (
        duplicates.groupby(by="doc_id")["label_id"].apply(list).iteritems()
    ):
        remove_labels_of_one_doc_by_index(
            annotations_without_duplicates, doc_id, label_indices, label_key
        )
    annotations_without_duplicates.to_json(output_file, lines=True, orient="records")


if __name__ == "__main__":
    # parse command line argument
    parser = argparse.ArgumentParser(
        description="Given an annotation file, this program removes the annotations of duplicated sentences keeping the first annotation."
    )
    parser.add_argument(
        "--input",
        type=str,
        help="Input annotation file. Jsonl file format expected.",
        required=True,
    )
    parser.add_argument(
        "--output",
        type=str,
        help="Output annotation file.",
        required=False,
        default="annotations-without-duplicates.jsonl",
    )
    parser.add_argument(
        "--text",
        type=str,
        help="Text key. Default is 'text'.",
        default="text",
        required=False,
    )
    parser.add_argument(
        "--label",
        type=str,
        help="Label key. Default is 'label'.",
        default="label",
        required=False,
    )
    args = parser.parse_args()

    main(args.input, args.text, args.label, args.output)
