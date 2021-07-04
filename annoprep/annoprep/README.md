# Setup

```shell script
# create the virtual environment with all dependencies
$ conda env create -f environment.yml
# activate it
$ conda activate doccano-export
# install the German spaCy model for text preprocessing 
$ python -m spacy download de_core_news_md
```