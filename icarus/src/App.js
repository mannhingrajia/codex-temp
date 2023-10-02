import React, { useState, useEffect } from 'react';

// this is the react component that you see on your https://localhost:3000/ 
function App() {
  // this hook is what changes the data on the screen

  const alt_decimals = 1;
  
  const [airData, setAirData] = useState({
    aircraft_alt: 1000,
    pada_alt: 1000,
    pada_dropped: false,
    lag: 0
  });
  
  // this hook is used to connect to the websocket and gives logs on the console
  useEffect(() => {
    let socket = null;

    const connect = () => {
      socket = new WebSocket('ws://localhost:5001');

      socket.onopen = (event) => {
        console.log('Connected to the server.');
      };

      socket.onerror = (error) => {
        console.log(`WebSocket error: ${error}`);
      };

      // this parses the json packet received
      socket.onmessage = (event) => {
        const altData = JSON.parse(event.data);
        setAirData((prevData) => {
          return {
            ...prevData,
            aircraft_alt: altData.aircraft_alt.toFixed(alt_decimals),
            pada_alt: altData.pada_alt.toFixed(alt_decimals),
            pada_dropped: altData.pada_dropped,
            time: altData.time
          };
        });
      };
      
      socket.onclose = (event) => {
        console.log('WebSocket connection closed. Reconnecting...');
        setTimeout(connect, 1000);  // Reconnect after 1 second
    };    
    };

    connect();

    return () => {
      if (socket) {
        socket.close();
      }
    };
  }, []);

  // yes this is html 
  return (
    <div className="App">
      <div className='main-data'>
        <h1 className='data-header'>Plane Altitude(ft):</h1>
        <h1 className='data-value'>{airData.aircraft_alt}</h1>
        <h1 className='data-header'>PADA Altitude(ft) - PADA dropped: {airData.pada_dropped ? "True" : "False"}</h1>
        <h1 className='data-value'>{airData.pada_alt}</h1>
        <h1 className='data-header'>Lag (ms)</h1>
        <h1 className='data-value'>{Date.now()-airData.time}</h1>
      </div>
    </div>
  );
}

export default App;
