import './App.css';
import Prediction from './Prediction';
import {useState, useCallback} from 'react';
import ModelComboBox, {cBox} from './components/ComboBox'
import Dropzone from "./components/Dropzone";
import ky from 'ky';
import axios from 'axios';

// Specify backend url prefix
/* const BACKEND_PREFIX = '/api'; */
const BACKEND_PREFIX = '';
const api = ky.create({ prefixUrl: BACKEND_PREFIX });
axios.defaults.baseURL = BACKEND_PREFIX;

function App() {
  const [documents, setDocuments] = useState([]);
  const [predictions, setPredictions] = useState([]);
  const [text, setText] = useState('');

  const updateText = useCallback((event) => {
    setText(event.target.value);
  }, [setText]);
  
  const classify = useCallback(async () => {
    const response = await api.post('prediction', {
      json: {
        'text': text,
	'selected_model': cBox.selectedOption
      }
    }).json();
    documents.push(text);
    setDocuments(documents);
    predictions.push(response['labels']);
    setPredictions(predictions);
    setText('');
  }, [setText, text, setDocuments, documents, setPredictions, predictions]);
  return (
    <div className="app">
      <h1 className="app-header">NEP Text Classification Demo</h1>
      <div className="input-panel">
        <textarea className="nep-text-area" value={text} onChange={updateText}/>
	{/* add components */}
        <Dropzone setText={setText} />
	<ModelComboBox/>
        <button className="submit-btn" onClick={classify}>Classify</button>
      </div>
      <div className="output-panel">
        {documents.slice().reverse().map((doc, index) => {
          return <Prediction doc={doc} labels={predictions[documents.length - index - 1]} 
			     nth={documents.length - index} modelType={cBox.selectedOption} />
        })}
      </div>
    </div>
  );
}

export default App;
