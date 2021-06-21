# Models

We investigated two model architectures. The first uses the averaged
word embedding of each sentence as a featurization and a 
Support Vector Classifier for the final classification. The second method
relies on pre-extracted (and optionally curated) keyphrases to encode
each sentence by the keyphrases it contains. For both methods, at inference,
we use spaCy's dependency parser to extract only the sentences containing
an (auxiliary) verb as the root of their dependency structure as valid
candidates for classification. We also included some custom sentence border
rules to prohibit certain characters such as quotes and newlines to force
a sentence split. See more in [utils.py:set_custom_sentence_boundary_rules()](utils.py#L20)


## Word Embedding Based

The code for the word embedding based method is in [linear.py](linear.py), since
initially the plan was to use a linear SVC kernel, which later proved inferior
to the RBF kernel. A new model can be created and fitted with:

```python
from linear import WordEmbeddingSVMClassifier
from pathlib import Path

clf = WordEmbeddingSVMClassifier(
    topic='ecology', 
    embeddings_path=Path('../models/ds-downsampled.bin'),
    kernel='rbf',
    normalize_tokens=True,
)
clf.fit(X, y)
clf.store('/path/to/storage')
```

When storing, a new directory with the name of the topic (here `ecology`) is created in `/path/to/storage`.
It contains a joblib dump of the trained scikit-learn's model `clf.joblib` and a joblib dump of required
metadata for loading the model `clf-meta.joblib`, e.g. the path to the used word embeddings. A model can then
be loaded and used with:

```python
clf = WordEmbeddingSVMClassifier.load(Path('/path/to/storage/ecology'))
```

The reason for the subdirectory to be created when storing the model is so that an ensemble from multiple classifiers
can be created. The functionality is readily available in [linear.py](linear.py). One needs to provide the directory
where the classifiers are stored (`/path/to/storage` above) and the ensemble will load all required models. When then
using the `predict()` method on a text, it will split the sentences and apply each classifier to every sentence. The
output will then be a multi-label classification (meaning each sentence can be classified as both belonging to topic X
and Y) in the doccano sequence annotation format:

```json
[
  // list of predictions
  // ...
  [
    <sentence-start index: integer>,
    <sentence-end index: integer>,
    "topic1,topic2"
  ]
]
```

Here is how the ensemble can be used:

```python
from linear import WESEnsemble
from pathlib import Path

ensemble = WESEnsemble.load(
    classifier_dir=Path('/path/to/storage'),
    embeddings_path=Path('../models/ds-downsampled.bin'),
)
predictions = ensemble.predict('''
    This is an entire NEP statement.
    It contains multiple sentences which will be automatically detected.
''')
```

Note that this time, the embeddings are provided to the ensemble when loading. This allows
for the same instance to be passed to all classifiers in the ensemble, greatly reducing
the memory requirement of the ensemble. However, if the classifiers in the ensemble
are trained on different word embeddings, they won't function properly!

## Keyphrase Based

The code for the keyphrase based method is in [keyphrase.py](keyphrase.py).
It's use is similar to the previous model:

```python
from keyphrase import KeyPhraseRandomForestClassifier, KPRFEnsemble
from pathlib import Path

clf = KeyPhraseRandomForestClassifier(
    topic='ecology',
    keyphrase_path=Path('../keyphrase_extraction/keyphrases-v2.csv'),
    normalize_tokens=True,
    classifier_kwargs=dict(
        # keyword arguments passed to scikit-learn's Random Forest Classifier
        max_depth=5,
        n_estimators=1000,
    )
)
clf.fit(X, y)
clf.store('/path/to/storage')

ensemble = KPRFEnsemble(
    classifier_dir=Path('/path/to/storage'), 
    keyphrase_path=Path('../keyphrase_extraction/keyphrases-v2.csv')
)
prediction = ensemble.predict('Some NEP document text...')
```

Note that since the extracted keyphrases were insufficient, keywords were
also obtained by extracting all individual words from each keyphrase. This
can be seen in the `load_keyphrases()`, as well as that the expected
keyphrases are a CSV file with a `keyphrase` column.

```python
@classmethod
def load_keyphrases(cls, keyphrase_path: Path):
    df = pd.read_csv(str(keyphrase_path), dtype=str)
    keyphrases = df['keyphrase'].tolist()

    # also add all keywords within keyphrases
    keyphrases.extend([w for kp in keyphrases for w in kp.split(' ')])
    return set(keyphrases)
```

# Training Data

The expected training data (`X, y`) above is:
* `X` - a list of sentences
* `y` - a list of `0.` or `1.` floats, whether this sentence belongs to the topic or no

The training data can be loaded more easily using [utils.py:load_training_data_from_csv()](utils.py#L10).
The function expects a `csv_path`, the path to a csv file containing a `sentence` and
a `label` column, and a `topic`. All sentences from a row with a `label` equal to
the provided topic will be marked as belonging to the positive class (`y[i] = 1.`), the
others as to the negative.

# Training notebooks and results

* [__deprecated_early_experiments](__deprecated_early_experiments)
    * contains early experiments with different models and an investigation of different 
      lemmatizers and stemming algorithms
    * also contains dictionaries of 
      
      ```{"normalized form": ["inflection 1", "inflection 2"]}```
    
    for all evaluated stemming and lemmatization algorithms in [__deprecated_early_experiments/dicts](__deprecated_early_experiments/dicts) 
* [evaluate-linear-model.ipynb](evaluate-linear-model.ipynb)
    * An early experiment, evaluating different kernels and word embeddings
    on the "balanced" dataset.
* [train-topic-classifiers-v1.ipynb](train-topic-classifiers-v1.ipynb)
    * training topic classifiers on the initial, "balanced", training data
    * N annotated sentences for each topic as positive instances, N/2 belonging
    to any other topic as negative, further N/2 belonging to no topic as negative
    * See issue #12
* [train-topic-classifiers-v2-imbalanced.ipynb](train-topic-classifiers-v2-imbalanced.ipynb)
    * training topic classifiers on the entire dataset, 
      using all sentences belonging to the current topic as positive,
      all others (belonging to other or no topics) as negative
* [train-topic-classifiers-v3-keyphrase.ipynb](train-topic-classifiers-v3-keyphrase.ipynb)
    * training and evaluation of keyphrase based classifiers on the
    entire dataset
* [investigate-sentence-length-issues.ipynb](investigate-sentence-length-issues.ipynb)
    * plots the sentence length of all types of predictions per topic - 
      true positives, false negatives, true negatives, false positives
    * used to investigate whether longer sentences are problematic for the
    word embedding based approach
* [results](results)
    * A folder containing the evaluation results (precision, recall, f-score) 
      of a 5-fold cross validation of each investigated model
    * See the naming convention of models below
    
## Naming conventions

For the word embedding based models, the following naming convention holds
for the stored model names

* < word embeddings name >-< SVC kernel name>
    * These are word embedding based models trained on the "balanced" dataset (just one such model)
    * [ds-downsampled-rbf](../models/ds-downsampled-rbf)
        * This model is using the RBF kernel, and was trained using
    the [ds-downsampled.bin](../models/ds-downsampled.bin) (see [../models/README.md](../models/README.md))
* imbalanced-< word embeddings name >-< SVC kernel name>
    * Word embedding based models trained on the entire dataset
* random-forest-keyphrases--< keyphrases name >
    * These are keyphrase based models, using the < keyphrases name > file
    in [../keyphrase_extraction](../keyphrase_extraction) to extract keyphrases from 