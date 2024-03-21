//  A test zmq subscriber (for ease of development) that reads from json files and publishes over websocket to react.
//  React apps can't directly read from zmq, so we need to use this server to bridge the gap.

// ws server initialized here to send data to react
const fs = require('fs');
const WebSocket = require('ws');
const wss = new WebSocket.Server({ port: 6002 });

function sleep(milliseconds) {
    const date = Date.now();
    let currentDate = null;
    do {
        currentDate = Date.now();
    } while (currentDate - date < milliseconds);
}

// WS server connection
wss.on('connection', function connection(ws) {
    console.log('WebSocket client connected');
    ws.on('close', function close() {
        console.log('WebSocket client disconnected');
    });

    // Send data to client when a new client connects
    for (let i = 1; i <= 6; i++) {
        const filename = `./test-data/${i}.json`;

        try {
            const data = fs.readFileSync(filename, 'utf8');
            const jsonData = JSON.parse(data);

            // Send JSON data to client
            ws.send(JSON.stringify(jsonData));
            console.log(`g${jsonData.predict_count} packet sent to client`);
        } catch (error) {
            console.error(`Error reading or sending data from ${filename}:`, error);
        }
        sleep(3000);
    }
});

// If you see this you are good to go and you dont ever have to look at this again
console.log("WebSocket server started on ws://0.0.0.0:6002");
