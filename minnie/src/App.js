import React, { useState } from 'react';
import './App.css'
import Sidebar from './components/Sidebar/Sidebar';
import LeafletMap from './components/LeafletMap/LeafletMap';

/**
 * App Component
 *
 * The main component of the application responsible for rendering
 * the LeafletMap and Sidebar components.
 */
const App = () => {
  // State for managing the selected key and updating Sidebar keys
  const [selectedKey, setSelectedKey] = useState(null);
  const [newSidebarKeys, refreshSidebarKeys] = useState(true)

  /**
   * Handles the selection of a key in the Sidebar component.
   * @param {string} key - The selected key.
   */
  const handleKeySelection = (key) => {
    setSelectedKey(key);
  };

  /**
   * Handles the refreshing of local storage keys.
   */
  const handleSidebarKeysRefresh = () => {
    refreshSidebarKeys(prevValue => !prevValue)
  };

  // Render the LeafletMap and Sidebar components
  return (
    <div className="App">
      <LeafletMap selectedKey={selectedKey} onNewKeysAdded={handleSidebarKeysRefresh} />
      <Sidebar onKeySelection={handleKeySelection} newSidebarKeys={newSidebarKeys} />
    </div>
  );
};

export default App;
