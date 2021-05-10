# Data Gathering

See the [related documentation](https://gitlab.fokus.fraunhofer.de/dana/textclassification-sp21/-/wikis/specifications/Web-Crawling) for details.

## Getting started

### Method 1: Anaconda

Install Anaconda, following the [official installation guide](https://docs.anaconda.com/anaconda/install/).

Then create a new virtual environment with the project's dependencies. From
the root of the project (where this README resides), run:

```shell script
$ conda env create -f environment.yml
```

### Method 2: PyPI

If you don't use Anaconda, it's still recommended to create a virtual python environment,
so that you don't pollute your global environment with unnecessary dependencies. You can
then install all the project's dependencies using PyPI by running:

```shell script
(new-crawler) $ pip install -r requirements.txt
```

## Crawl NEP statements

To start crawling NEP statements from a certain year, first make sure you
have activated the python environment you installed the dependencies in. If using Anaconda,
you can run:

```shell script
$ conda activate nep-crawler
```

Then you can start the crawling process by running, e.g. for 2019:

```shell script
(new-crawler) $ python crawl.py --year 2019
```

This will create and start filling the `./var` directory, which stores:

* `nep-2019.csv` - 
    a CSV file with the crawled information, including date, author, web text, etc.
* `./pdf/` - a directory containing all crawled PDF files
* `job-persistence-2019` - a directory storing the crawler's progress. It is used
    to be able to resume the crawling process after it has been interrupted.
* `crawler.log` - logs of the crawling process

At any time, you can stop the crawling process by hitting `Ctrl-C`. It can later be
resumed by running the exact same command, e.g. for the example above run:

```shell script
(new-crawler) $ python crawl.py --year 2019
```

