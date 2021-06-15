import './ComboBox.css'
import {useState} from 'react';
import ComboBox from 'react-responsive-combo-box';

let cBox = {};

const ModelComboBox = () => {
    const [selectedOption, setSelectedOption] = useState("");
    const modelOptions = ['Embedding Linear SVM', 'Embedding RBF SVM', 'Key-Phrase SVM'];
    if (selectedOption.length >0){
      cBox.selectedOption = selectedOption;
    }
    else{
      cBox.selectedOption = modelOptions[0];
    }
    //cBox.selectedOption = selectedOption.length > 0 ? selectedOption : modelOptions[0];
    return (
      <div class="modelDiv">
        <p style={{color: "#ffff"}}>
          The selected model -{" "}
          <span style={{ fontWeight: "bold" }}>
            {" "}
            {selectedOption.length > 0 ? selectedOption : modelOptions[0]}
          </span>
        </p>
        <p>
          <ComboBox
            options={modelOptions}
            placeholder="choose model"
            defaultIndex={4}
            optionsListMaxHeight={300}
            style={{
              width: "350px",
              marginTop: "50px",
            }}
            focusColor="#2ea44f"
	    renderOptions={(option) => (
              <div className="comboBoxOption">{option}</div>
            )}
	    onSelect={(option) => setSelectedOption(option)}
            onChange={(event) => console.log(event.target.value)}
            enableAutocomplete
	  />
	</p>
      </div>
    )
}

export default ModelComboBox
export {cBox}

