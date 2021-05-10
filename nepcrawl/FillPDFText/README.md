# Install tika-python

`pip install tika`

# Install Tesseract
## Installing Tesseract on Ubuntu
1. `sudo apt-get update`
2. `sudo apt-get install tesseract-ocr`
3. To add language packs, see what's available then, e.g. sudo apt-get install tesseract-ocr-fra

## Installing Tesseract on Mac
`brew install tesseract`

## Installing Tesseract on Windows
See [UB-Mannhein](https://github.com/UB-Mannheim/tesseract/wiki)

# Install Java JDK
In order to start the Apache tika server, you need to install Java JDK of course.
OpenJDK is enough.

# Terminate Apache tika server.
According to the author of tika-python 

"kill Tika server (if already running):

```bash
ps aux | grep java | grep Tika
kill -9 PID
```
"

