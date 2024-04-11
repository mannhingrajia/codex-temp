import React, { useState, useEffect } from 'react';
import './Sidebar.css';

/**
 * Sidebar Component
 *
 * Displays a sidebar with the list of predictions
 * Allows users to select a prediction and copy its prediction coords to the clipboard.
 */
const Sidebar = ({ allPredictions, selectedPrediction, onKeySelection }) => {
  const [copiedKey, setCopiedKey] = useState('');

  // Function to handle click events on prediction keys
  const handleClickEvent = (key, message) => {
    onKeySelection(key);
    navigator.clipboard.writeText(message)
      .then(() => {
        setCopiedKey(key);
        setTimeout(() => {
          setCopiedKey('');
        }, 1000);
      })
      .catch((error) => {
        console.error('Failed to copy: ', error);
      });
  };

  return (
    <div className='data-block'>
      <img className='logo' src="\aero_white.png" alt="aero logo"></img>
      <ul className='allPredictions'>
        {allPredictions.map((prediction) => {
          const key = prediction.predict_count;
          const message = `${prediction.predict.lat}, ${prediction.predict.lng}`
          return (
            <li key={key} onClick={() => handleClickEvent(key, message)} className={selectedPrediction === key ? 'selected' : ''}>
              {copiedKey === key ? '✓ Copied!' : `G${key}`}
            </li>
          );
        })}
      </ul>
    </div>
  );
};

export default Sidebar;