import spacy
import nltk
import subprocess
import math

from typing import List
from tqdm import tqdm
from joblib import Parallel, delayed
from spacy.util import minibatch
from pathlib import Path


def count_lines(file: Path):
    """
    Returns the lines the file contains
    """
    try:
        count = int(subprocess.check_output(['wc', '-l', file]).split()[0])
        return count
    except:
        lines_count = 0

        with open(file, 'r', encoding='utf-8') as f:
            for _ in f:
                lines_count += 1

        return lines_count


class Normalizer:
    def __init__(self, n_processes=4, minibatch_size=128, batch_size=1024, chunks_at_once=100, verbose=True):
        self.n_processes = n_processes
        self.minibatch_size = minibatch_size
        self.batch_size = batch_size
        self.chunks_at_once = chunks_at_once
        self.verbose = verbose

        self.nlp = None
        self.stemmer = None

    def copy(self):
        new_instance = self.__class__(
            n_processes=self.n_processes,
            minibatch_size=self.minibatch_size,
            batch_size=self.batch_size,
            chunks_at_once=self.chunks_at_once,
            verbose=True,
        )
        new_instance.load_models()

        return new_instance

    def load_models(self):
        self.nlp = spacy.load('de_core_news_md', disable=['ner', 'lemmatizer', 'parser'])
        self.stemmer = nltk.stem.snowball.GermanStemmer()

    def _normalize_batch(self, chunk: List[str]):
        if self.nlp:
            if self.n_processes > 1:
                raise RuntimeError("Don't load nlp in main process! "
                                   "This results in a large message passing overhead in parallelization")
            else:
                return self._transform_batch_spacy(chunk)

        global instance

        try:
            instance
        except:
            instance = self.copy()

        return instance._transform_batch_spacy(chunk)

    def _transform_batch_spacy(self, chunk: List[str]):
        transformed_chunk = []
        for doc in self.nlp.pipe(chunk, batch_size=self.batch_size):
            transformed_chunk.append(self._normalize_doc(doc))

        return transformed_chunk

    def _normalize_doc(self, doc):
        return ' '.join([f"{self.stemmer.stem(t.text).lower()}_{t.pos_}" for t in doc])

    def normalize(self, input_file: Path, output_file: Path):
        if self.verbose:
            print('Counting lines...')

        line_count = count_lines(input_file)

        if self.verbose:
            print('Done.\nPreprocessing texts...')

        current_chunks = []
        texts_per_cycle = self.batch_size * self.n_processes * self.chunks_at_once
        progress_bar = tqdm(total=math.ceil(line_count / texts_per_cycle)) if self.verbose else None
        corpus = open(input_file, 'r', encoding='utf-8')
        output = open(output_file, 'w', encoding='utf-8')

        with Parallel(
                n_jobs=self.n_processes,
                backend="multiprocessing",
                prefer="processes"
        ) as parallel:
            for i, line in enumerate(corpus):
                current_chunks.append(line)

                # a whole chunk was read, preprocess
                if (i + 1) % texts_per_cycle == 0 or i == line_count - 1:
                    batches = minibatch(current_chunks, size=self.batch_size)
                    results = parallel(delayed(self._normalize_batch)(batch) for batch in batches)

                    # synchronization barrier, write intermediate results to file
                    for result in results:
                        for transformed_line in result:
                            output.write(transformed_line)
                            output.write('\n')

                    # start new chunk
                    current_chunks = []

                    if self.verbose:
                        progress_bar.update(1)

        if self.verbose:
            print('Done.')
            progress_bar.close()

        corpus.close()
        output.close()
