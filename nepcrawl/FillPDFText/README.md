# (Data Extraction) Fill extracted text data from PDF into crawled CSV table.

# Getting started

## Install tika-python

`pip install tika`

## Install Tesseract
### Installing Tesseract on Ubuntu
1. `sudo apt-get update`
2. `sudo apt-get install tesseract-ocr`
3. To add language packs, see what's available then, e.g. sudo apt-get install tesseract-ocr-fra

### Installing Tesseract on Mac
`brew install tesseract`

### Installing Tesseract on Windows
See [UB-Mannhein](https://github.com/UB-Mannheim/tesseract/wiki)

## Install Java JDK
In order to start the Apache tika server, you need to install Java JDK of course.
OpenJDK is enough.

## Short instruction

### Starting the script
To start the script, you should make sure that you have the crawled CSV file `nep-{year}.csv` and
the file specified PDF files stored in your `nepcrawl/var/` directory.
Then type

```shell script
$ python fillPDFtext.py
```
The script will read the crawled CSV file `nep-{year}.csv` and generate a new CSV file named `_nep-{year}_filled.csv`
in the same directory, which will be filled the PDF text in column `pdf_text`.

### Program termination due to manually abortion and server time out.

Since the PDF extraction runs through Apache tika server (REST) and may take some time for the OCR process, 
it may results in a time out error when you are especially using a slow machine. Or if you terminate the
program by `Ctrl-C` cause you want to take a break or whatever, 
you can always restart the program by calling the same file `fillPDFtext.py` like above. There is a checkpoint 
workaround setup to skip the rows in CSV file that you have filled.

## Terminate Apache tika server.

The Apache tika RESTful server won't be automatically terminated if you stop the program, you have to manually kill the 
server by, according to the author of tika-python ---

"kill Tika server (if already running):

```bash
ps aux | grep java | grep Tika
kill -9 PID
```
"

