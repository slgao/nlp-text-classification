import numpy as np
import spacy
from spacy.tokens import Doc, Token
from spacy.matcher import Matcher

from graph import BiDirectionalGraph
from pagerank import PageRank
from typing import Iterable
from utils import optional_pbar


def default_normalize(token: Token):
    return f'{token.lemma_}_{token.pos_}'


class TextRank:
    def __init__(self, *,
        normalize=default_normalize,
        patterns=(
            # Adj Noun
            [
                {"POS": "ADJ", "OP": "*"},
                {"POS": {"IN": ["NOUN", "PROPN"]}, "OP": "+"},
            ],
            # Verb Determiner Noun
            [
                {"POS": "VERB"},
                {"POS": "DET"},
                {"POS": {"IN": ["NOUN", "PROPN"]}, "OP": "+"},
            ],
            # Determiner Noun Verb
            [
                {"POS": "DET"},
                {"POS": {"IN": ["NOUN", "PROPN"]}, "OP": "+"},
                {"POS": "VERB"},
            ],
        ),
        window_size: int = 2,
        verbose: bool = False,
        topn: int = 300,
        max_keyphrase_length=3,
    ):
        self.nlp = spacy.load('de_core_news_md', disable=['ner'])
        self.normalize = normalize
        self.patterns = patterns
        self.window_size = window_size
        self.verbose = verbose
        self.topn = topn
        self.max_keyphrase_length = max_keyphrase_length

    def rank(self, documents: Iterable[str]):
        matcher = Matcher(self.nlp.vocab)
        matcher.add("key_phrase", patterns=list(self.patterns))

        graph = BiDirectionalGraph()
        candidates = set()

        if self.verbose:
            print('Parsing text, extracting candidate keyphrases...')

        # parse text, extract candidates and edges in pagerank graph
        pbar = optional_pbar(self.verbose)
        for doc in pbar(self.nlp.pipe(documents, batch_size=16)):
            for sentence in doc.sents:
                if sentence.root.pos_ not in ['VERB', 'AUX']:
                    continue

                # add edges
                for i, token in enumerate(sentence):
                    for prev_token in sentence[max(0, i - 2 * self.window_size):i]:
                        graph.increment_edge(self.normalize(token), self.normalize(prev_token))

                # add matched candidate key phrases
                matched_phrases = matcher(sentence)
                for _, p_start, p_end in matched_phrases:
                    n_gram = sentence[p_start:p_end]

                    if p_end - p_start > self.max_keyphrase_length:
                        continue

                    candidates.add(' '.join([self.normalize(token) for token in n_gram]))

        if self.verbose:
            print(f'Extracted {len(graph.nodes)} unique tokens.')
            print('Ranking candidates with TextRank...')

        # compute pagerank score
        graph.freeze()
        pagerank = PageRank(graph=graph, verbose=self.verbose, sequence_length=self.max_keyphrase_length)
        pagerank.compute()

        if self.verbose:
            print('Sorting candidates by rank...')

        # retrieve top candidates
        candidates = list(candidates)
        scores = [pagerank[candidate.split(' ')] for candidate in candidates]
        sort_idx = np.argsort(scores)[::-1]

        if self.topn > 0:
            sort_idx = sort_idx[:self.topn]

        if self.verbose:
            print('Done.')

        # return candidates and their scores
        return list(zip(
            np.array(candidates)[sort_idx],
            np.array(scores)[sort_idx]
        ))
