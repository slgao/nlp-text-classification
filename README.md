# NLP Text Classification — Document Classification Demonstrator

A demonstrator for AI-based **document classification**, built as the *Software Project
"Semantic Technologies"* (Softwareprojekt Semantische Technologien) at **Freie Universität
Berlin**, Summer Semester 2021, in cooperation with a real industry client.

The system extracts content from heterogeneous text documents (incl. PDFs) and classifies
their sentences into topics, then presents the results in an interactive web application.
The work followed the six phases of the **CRISP-DM** process — business understanding, data
understanding, data preparation, modeling, evaluation and deployment.

> **About this copy:** this is a cleaned, re-hosted version of the original team repository.
> Large binary artifacts (trained models, word embeddings and corpora that were tracked via
> Git LFS) have been removed to keep the repository lightweight — the code, notebooks and the
> full web demonstrator remain. See [Data & models](#data--models).

---

## What it does

The end-user demonstrator lets a user:

1. **Provide a document** — either paste raw text or drag-and-drop a **PDF**, which is parsed
   to text on the server via **Apache Tika** (with an OCR fallback for scanned documents).
2. **Choose a classification model** from a drop-down (the trained ensembles, see below).
3. **Classify** the text. Each sentence is assigned zero, one or several topic labels
   (multi-label classification).
4. **Inspect the result** — the predicted topic spans are rendered **inline, highlighted over
   the original text**, so it is immediately visible which passage was classified as what.

Topics covered by the trained classifiers include *ecology, economy, electromagnetic, health,
human* and *quality of life*.

---

## Architecture

```
            ┌─────────────────────────┐        ┌──────────────────────────────┐
  Browser ──▶  React SPA (Nginx)       │  /api  │  Flask REST API              │
            │  • text input / PDF drop ├───────▶│  • /extract  (PDF → text)    │
            │  • model selector        │        │  • /prediction (classify)    │
            │  • inline label rendering│◀───────┤  • spaCy + scikit-learn      │
            └─────────────────────────┘  JSON   └───────────────┬──────────────┘
                                                                 │
                                                          ┌──────▼───────┐
                                                          │ Apache Tika  │
                                                          │ (PDF parsing)│
                                                          └──────────────┘
```

- **Frontend** — a React single-page app: text area, drag-and-drop PDF upload with live upload
  progress, a model-selector combo box, and a component that renders the per-sentence topic
  labels as highlighted spans over the source text. Served as a static build by **Nginx**,
  which also reverse-proxies `/api` to the backend.
- **Backend** — a **Flask** REST API exposing `/extract` (PDF text extraction) and
  `/prediction` (sentence classification). Loads the trained classifier ensembles at startup.
- **PDF parsing** — **Apache Tika**, run as its own service.
- **Deployment** — the whole stack runs via **Docker Compose** (frontend + backend + Tika).

The classification API returns predictions in the **doccano sequence-annotation format**:

```json
[ [start_index, end_index, "topic1,topic2"], ... ]
```

---

## Repository structure

The repository mirrors the data-science pipeline from raw documents to a deployed demonstrator:

| Path | Purpose |
|------|---------|
| `nepcrawl/` | **Data gathering** — a resumable web crawler that downloads source documents (PDFs + metadata) per year, writing a CSV index, the PDF files and crawl logs. |
| `annoprep/` | **Annotation** — scripts supporting the manual annotation workflow (doccano) plus the stored annotations. |
| `corpus-creation/` , `corpora/` | **Data preparation** — building and pre-processing the text corpora used for training/evaluation. |
| `keyphrase_extraction/` | **Feature engineering** — extraction and iterative cleaning of keyphrases used by the keyphrase-based model. |
| `model/` | **Modeling** — the two model architectures (code), training/evaluation notebooks and cross-validation results. See [`model/README.md`](model/README.md). |
| `models/` | **Trained artifacts** — stored classifier ensembles and word embeddings *(removed in this copy; see below)*. |
| `demonstrator/` | **Deployment** — the user-facing apps: a **React + Flask** web app (`react-flask/`), earlier **Streamlit** prototypes, and the UI/interface design. |
| `demos/` , `exploration/` | Exploratory notebooks and demos. |
| `documentation/` | Project documentation. |

---

## Machine-learning approach

Two sentence-classification architectures were investigated (details in
[`model/README.md`](model/README.md)):

1. **Word-embedding + SVM** — each sentence is featurized as the averaged word embedding of its
   tokens and classified with a Support Vector Classifier (RBF kernel performed best).
2. **Keyphrase + Random Forest** — each sentence is encoded by the curated keyphrases it
   contains and classified with a Random Forest.

For both, at inference time **spaCy**'s dependency parser is used to select candidate sentences
(those containing an auxiliary/main verb as the dependency root), with custom sentence-boundary
rules. A per-topic **ensemble** applies one binary classifier per topic, yielding the
multi-label output described above. Models were evaluated via 5-fold cross-validation
(precision / recall / F-score).

---

## Tech stack

**Frontend:** React, JavaScript (ES6+), Axios / ky, Nginx
**Backend / ML:** Python, Flask, Flask-CORS, Apache Tika, spaCy (`de_core_news_md`),
scikit-learn (SVC, RandomForest), Word Embeddings
**Tooling:** Docker, Docker Compose, Anaconda / Conda

---

## Running the demonstrator

Full setup instructions are in [`demonstrator/react-flask/README.md`](demonstrator/react-flask/README.md).

**With Docker Compose (recommended):**

```shell
docker-compose -f docker-compose.prod.yml up
# then open http://localhost/
```

**Manual (development):**

```shell
# Client
cd demonstrator/react-flask/client
yarn install && yarn build

# Server
cd ../server
conda env create -f environment.yml
conda activate nep-demonstrator
python -m spacy download de_core_news_md
python main.py
```

---

## Data & models

The trained models, word embeddings and text corpora were originally tracked with **Git LFS**
and are **not included** in this cleaned copy. The full pipeline (crawling → annotation →
corpus creation → training) can regenerate them; the demonstrator requires the trained
classifier ensembles to be present under `models/` to serve predictions.

---

## Credits

A team project carried out for the FU Berlin *Semantic Technologies* software project
(SoSe 2021) together with a real client. This repository preserves the original
multi-contributor commit history.
