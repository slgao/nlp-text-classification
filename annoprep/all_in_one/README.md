# Annotation Process

The script annotation_api.py is structured as a API to support 
the annotation process. The most important element of the API
is the AnnotationProcess class. The AnnotationProcess class
is used to start or continue a annotation process.

The supported annotation process is summarized as follows:

0. Input: tika output
1. Sentence Sequence Labeling
2. Sentence Classification
3. Peer Review
4. Create Curated Dataset

For each step there is a dedicated method in the AnnotationProcess class. Please refer to the code documentation for more details.

## Getting started

Create Python virtualenvironment with Python >= 3.7

Run:
```
pip install -r requirements.txt
```

If you want to use the example.ipynb jupyter notebook
you need to install jupyter, too:

```
pip install jupyter
```
