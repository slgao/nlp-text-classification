import os
import sys
import tempfile
from pathlib import Path

# pdf extraction
import tika
from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from werkzeug.exceptions import NotFound
from werkzeug.middleware.dispatcher import DispatcherMiddleware

import shut_down_server
from extractor import extract_text
from settings import (embedding_rbf_down_model_path,
                      embedding_rbf_up_model_path, embeddings_path,
                      keyphrase_model_path, keyphrase_path, model_code_path)

sys.path.insert(0, str(model_code_path))
from keyphrase import KPRFEnsemble
from linear import WESEnsemble

load_dotenv()  # take environment variables from .env.


def no_app(environ, start_response):
    return NotFound()(environ, start_response)


app = Flask(__name__)
CORS(app)
clf_WES_rbf_down = WESEnsemble(classifier_dir=embedding_rbf_down_model_path,
                               embeddings_path=embeddings_path)
clf_WES_rbf_up = WESEnsemble(classifier_dir=embedding_rbf_up_model_path,
                             embeddings_path=embeddings_path)
clf_KPRF = KPRFEnsemble(classifier_dir=keyphrase_model_path,
                        keyphrase_path=keyphrase_path)
models = {
    'Embedding RBF ds-downsampled classifier': clf_WES_rbf_down,
    'Embedding RBF ds-upsampled classifier': clf_WES_rbf_up,
    'Key-Phrase classifier': clf_KPRF
}

# Set backend url prefix
# app.wsgi_app = DispatcherMiddleware(no_app, {"/api": app.wsgi_app})
app = Flask(__name__, static_folder='../client/build', static_url_path='/')


@app.route('/', methods=['GET'])
def send_client():
    return app.send_static_file('index.html')


def shutdown_server():
    func = request.environ.get('werkzeug.server.shutdown')
    if func is None:
        raise RuntimeError('Not running with the Werkzeug Server')
    func()


@app.route('/shutdown', methods=['POST'])
def shutdown():
    # shutdown flask server
    shutdown_server()
    # shutdown tika server
    tika_proc = shut_down_server.get_tika_proc()
    shut_down_server.shut_proc(tika_proc)
    return 'Server shutting down...'


@app.route('/prediction', methods=['POST'])
def send_prediction():
    data = request.get_json()
    text = data['text']
    clf = models.get(data.get('selected_model'))
    if clf:
        y = clf.predict(text)
    else:
        y = []
    return jsonify(dict(labels=y))


@app.route('/extract', methods=['POST'])
def extract_pdf_files():
    contents = ""
    for pdf in request.files.getlist('file'):
        pdf_stream = pdf.read()
        fp = tempfile.NamedTemporaryFile()
        # write to temp PDF file
        fp.write(pdf_stream)
        try:
            content, is_ocr = extract_text([Path(fp.name)])
        except:
            content = "Error occurred when extracting text from PDF"
        contents += content
        # delete temp file after extracting.
        fp.close()
    return jsonify({'text': contents})


if __name__ == '__main__':
    tika.initVM()
    app.run(debug=True, port=os.environ.get("APP_PORT"))
