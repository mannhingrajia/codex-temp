import React, { useState, useEffect } from 'react';

// this is the react component that you see on your https://localhost:3000/
function App() {

  const alt_decimals = 1;

  // this hook is what changes the data on the screen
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
      <div className='data-container'>
        <div className='data-block'>
          <h2>Plane Altitude</h2>
          <h1>{airData.aircraft_alt}</h1>
          <h3>ft</h3>
        </div>
        {airData.pada_dropped && ( //if pada_dropped is true, then show pada_alt
          <div className='data-block'>
            <h2>PADA Drop Altitude</h2>
            <h1>{airData.pada_alt}</h1>
            <h3>ft</h3>
          </div>
        )}
        {!airData.pada_dropped && ( //if pada_dropped is false, then show waiting message
          <div className='data-block'>
            <h2>Waiting on PADA drop...</h2>
          </div>
        )}
        <div className='latency-container'>
          <div className='latency-block total-latency'>
            <h3 >Total Latency </h3>
            <h3 >{Date.now()-airData.time} ms</h3>
          </div>
          <div className='latency-block'>
            <h3>Plane data</h3>
            <h3>{Date.now()-airData.time} ms</h3>
          </div>
          <div className='latency-block'>
            <h3>Server</h3>
            <h3>{Date.now()-airData.time} ms</h3>
          </div>
          <div className='latency-block'>
            <h3>Mercury</h3>
            <h3>{Date.now()-airData.time} ms</h3>
          </div>
          <div className='latency-block'>
            <h3>React</h3>
            <h3>{Date.now()-airData.time} ms</h3>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
