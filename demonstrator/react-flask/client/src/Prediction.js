import './Prediction.css';
import {useState, useCallback} from 'react';

function Prediction(props) {
    const snippets = [];
    const labels = [];
    let lastSnippetEnd = 0;
    for (let i = 0; i < props.labels.length; i++) {
        const [start, end, label] = props.labels[i];

        if (lastSnippetEnd < start) {
            snippets.push(props.doc.substring(lastSnippetEnd, start));
            labels.push(null);
        }

        snippets.push(props.doc.substring(start, end));
        labels.push(label);
        lastSnippetEnd = end;
    }

    if (lastSnippetEnd !== props.doc.length) {
        snippets.push(props.doc.substring(lastSnippetEnd, props.doc.length));
        labels.push(null);
    }

    return (
        <div className="prediction">
            <h2 className="prediction-label">#{props.nth}</h2>
            <p className="prediction-content">
                {snippets.map((snippet, index) => {
                    return <div className={`snippet ${labels[index] === null ? '' : 'snippet-prediction'}`}>
                        <span className="text">{snippet}</span>
                        <span className="label">{labels[index]}</span>
                    </div>
                })}
            </p>
        </div>
    );
}

export default Prediction;
