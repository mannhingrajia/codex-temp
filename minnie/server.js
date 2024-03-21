//  A zmq subscriber that reads from zmq and publishes over websocket to react.
//  React apps can't directly read from zmq, so we need to use this server to bridge the gap.

// ZMQ subscriber initialized here
var zmq = require("zeromq"),
  sock = zmq.socket("sub");

// WS server initialized here to send data to react
const WebSocket = require('ws');
const wss = new WebSocket.Server({ port: 6002 });
let currentData = {};

sock.bindSync(`tcp://*:6001`, (err) => { // Bind fails because we don't wait for bind or smth, bindSync works
  if (err) throw err;
  console.log(`ZeroMQ publisher bound to port 6001`);
});
sock.subscribe("");

sock.on('message', function(message) {
    try {
        currentData = JSON.parse(message);
        wss.clients.forEach(function each(client) {
            if (client.readyState === WebSocket.OPEN) {
                client.send(JSON.stringify(currentData));
            }
        });

        currentData = currentData.filter(item => item.type !== 'composite_image'); // Remove the "composite_image" object
        console.log(currentData);
    } catch (error) {
        console.error('Error parsing ZMQ message:', error);
    }
});

// WS server connection
wss.on('connection', function connection(ws) {
    console.log('WebSocket client connected');

    ws.on('close', function close() {
        console.log('WebSocket client disconnected');
    });
});

// If you see this you are good to go and you dont ever have to look at this again
console.log("WebSocket server started on ws://0.0.0.0:6002");