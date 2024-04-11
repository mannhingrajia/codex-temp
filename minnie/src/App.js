import React, { useEffect, useState } from 'react';
import L from 'leaflet';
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
  const [selectedPrediction, setSelectedPrediction] = useState(null);
  const [allPredictions, addPrediction] = useState(() => {
    const storedPredictions = Object.values(localStorage).map((prediction) => JSON.parse(prediction));
    storedPredictions.sort((a, b) => a.predict_count - b.predict_count);
    return storedPredictions;
  }); // Load all predictions from localStorage

  // UseEffect for creating ws connection and receiving new predictions
  useEffect(() => {
    let socket = null;

    const connect = () => {
      socket = new WebSocket('ws://localhost:6002');

      socket.onopen = () => {
        console.log('Connected to the server.');
      };

      socket.onerror = (error) => {
        console.log(`WebSocket error: ${error}`);
      };

      socket.onmessage = (event) => {
        console.log('Received data from websocket');
        const prediction = JSON.parse(event.data);
        const newPrediction = {
          top_left: L.latLng(prediction.top_left_gps_lat, prediction.top_left_gps_long),
          top_right: L.latLng(prediction.top_right_gps_lat, prediction.top_right_gps_long),
          bottom_left: L.latLng(prediction.bottom_left_gps_lat, prediction.bottom_left_gps_long),
          predict: L.latLng(prediction.predict_gps_lat, prediction.predict_gps_long),
          composite_image: prediction.composite_image,
          predict_count: prediction.predict_count,
          path: prediction.path.map((point) => L.latLng(point[0], point[1]))
        }

        // Add new prediction to the list of all predictions and localStorage
        addPrediction((prevData) => {
          const existingIndex = prevData.findIndex((prediction) => prediction.predict_count === newPrediction.predict_count);
          if (existingIndex !== -1) {
            prevData[existingIndex] = newPrediction;
            return [...prevData];
          } else {
            const newData = [...prevData, newPrediction];
            newData.sort((a, b) => a.predict_count - b.predict_count);
            return newData;
          }
        });

        localStorage.setItem(newPrediction.predict_count, JSON.stringify(newPrediction));
        setSelectedPrediction(newPrediction.predict_count);
      };

      socket.onclose = () => {
        console.log('WebSocket connection closed. Reconnecting...');
        setTimeout(connect, 1000); // Reconnect after 1 second
      };
    };

    connect();

    return () => {
      socket.close();
    }
  }, []);

  // Function to handle key selection
  const handleKeySelection = (key) => {
    setSelectedPrediction(key);
  };

   // Function to handle key selection
   const handleHomeEvent = () => {
    setSelectedPrediction(null);
  };

  // Render the LeafletMap and Sidebar components
  return (
    <div className="App">
      <Sidebar allPredictions={allPredictions} selectedPrediction={selectedPrediction} onKeySelection={handleKeySelection} />
      <LeafletMap allPredictions={allPredictions} selectedPrediction={selectedPrediction} onHome={handleHomeEvent} />
    </div>
  );
};

export default App;