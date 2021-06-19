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

BASE_DIR = Path(__file__).parent
model_code_path = (BASE_DIR / '../../../model').resolve()
model_path = (BASE_DIR / '../../../models/ds-downsampled-rbf/').resolve()
embeddings_path = (BASE_DIR / '../../../models/ds-downsampled.vec').resolve()

sys.path.insert(0, str(model_code_path))
from linear import WESEnsemble

load_dotenv()  # take environment variables from .env.

def no_app(environ, start_response):
    return NotFound()(environ, start_response)


app = Flask(__name__) 
CORS(app)
clf = WESEnsemble(classifier_dir=model_path, embeddings_path=embeddings_path)

# Set backend url prefix
app.wsgi_app = DispatcherMiddleware(no_app, {"/api": app.wsgi_app})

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
    print(f'using model {data["selected_model"]}')
    y = clf.predict(text)
    print(f'y={y}')
    return jsonify(dict(labels=y))


@app.route('/extract', methods=['POST'])
def extract_pdf_files():
    print(f'{request.files["file"]}')
    pdf_stream = request.files['file'].read()
    fp = tempfile.NamedTemporaryFile()
    # write to temp PDF file
    fp.write(pdf_stream)
    try:
        content, is_ocr = extract_text([Path(fp.name)])
    except:
        content = "Error occurred when extracting text from PDF"
    # delete temp file after extracting.
    fp.close()
    return jsonify({'text': content})


if __name__ == '__main__':
    tika.initVM()
    app.run(debug=True, port=os.environ.get("APP_PORT"))
