import os
import sys
from flask_cors import CORS
from flask import Flask, send_from_directory, jsonify, request
from dotenv import load_dotenv
from pathlib import Path
import utils


BASE_DIR = Path(__file__).parent
model_code_path = (BASE_DIR / '../../../model').resolve()
model_path = (BASE_DIR / '../../../models/ds-downsampled-rbf/').resolve()
embeddings_path = (BASE_DIR / '../../../models/ds-downsampled.vec').resolve()

sys.path.insert(0, str(model_code_path))
from linear import WESEnsemble

load_dotenv()  # take environment variables from .env.

app = Flask(__name__, static_folder='../client/build', static_url_path='/')
CORS(app)
clf = WESEnsemble(classifier_dir=model_path, embeddings_path=embeddings_path)


@app.route('/', methods=['GET'])
def send_client():
    return app.send_static_file('index.html')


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
    debug = True
    print(f'{request.files["file"]}')
    pdf_file = request.files['file'].read()
    # TODO: extract the pdf here
    
    if debug:
        text = utils.test_texts[0]
        return jsonify({'text': text})


if __name__ == '__main__':
    app.run(debug=True, port=os.environ.get("APP_PORT"))
