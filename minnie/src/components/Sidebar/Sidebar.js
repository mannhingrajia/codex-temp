import React, { useState, useEffect } from 'react';
import './Sidebar.css';

/**
 * Sidebar Component
 *
 * Displays a sidebar with a list of keys from local storage.
 * Allows users to select a key and copy its value to the clipboard.
 *
 * @param {function} onKeySelection - Function to handle key selection.
 * @param {boolean} newSidebarKeys - Boolean indicating if new keys are added to local storage.
 */
const Sidebar = ({ onKeySelection, newSidebarKeys }) => {
  const [localStorageKeys, setLocalStorageKeys] = useState([]);
  const [copiedKey, setCopiedKey] = useState('');

  // useEffect to rerender Sidebar if new localStorage keys have been added
  useEffect(() => {
    // Get the keys from localStorage and parse them into an array of objects
    const keys = Object.keys(localStorage).map(key => {
      const storedData = JSON.parse(localStorage.getItem(key));
      return { key, predict_count: storedData.predict_count };
    });

    // Store keys in decreasing order of image_count
    keys.sort((a, b) => a.predict_count - b.predict_count);
    const sortedKeys = keys.map(item => item.key);
    setLocalStorageKeys(sortedKeys);
  }, [newSidebarKeys]);

  // Function to handle key click event
  const handleKeyClick = (key, message) => {
    // Call the onKeySelection prop with the selected key
    onKeySelection(key);

    // Copy the key to the clipboard
    navigator.clipboard.writeText(message)
      .then(() => {
        setCopiedKey(key);
        setTimeout(() => {
          setCopiedKey('');
        }, 2000);
      })
      .catch((error) => {
        console.error('Failed to copy: ', error);
      });
  };

  return (
    <div className='data-block'>
      <img className='logo' src="\white_logo.png" alt="aero logo"></img>
      <ul className='localStorage-keys'>
        {localStorageKeys.map((key) => {
          const storedData = JSON.parse(localStorage.getItem(key));
          const message = `${storedData.predict.lat}, ${storedData.predict.lng}`
          return (
            <li key={key} onClick={() => handleKeyClick(key, message)}>
              {copiedKey === key ? '✓ Copied!' : `G${storedData.predict_count}`}
            </li>
          );
        })}
      </ul>
    </div>
  );
};

export default Sidebar;
