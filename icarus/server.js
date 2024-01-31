// zmq subscriber initialized here
var zmq = require("zeromq"),
  sock = zmq.socket("sub");

// ws server initialized here to send data to react
const WebSocket = require('ws');
const wss = new WebSocket.Server({ port: 5001 });
let currentData = {};


sock.bindSync(`tcp://*:6000`, (err) => { // bind fails because we don't wait for bind or smth, bindSync works
  if (err) throw err;
  console.log(`ZeroMQ publisher bound to port 6000`);
});
sock.subscribe("");
console.log("Subscriber bound to port 6000");

sock.on('message', function(message) {
    try {
        currentData = JSON.parse(message);
        wss.clients.forEach(function each(client) {
            if (client.readyState === WebSocket.OPEN) {
                client.send(JSON.stringify(currentData));
            }
        });
    } catch (error) {
        console.error('Error parsing ZMQ message:', error);
    }
});


// ws server connection
wss.on('connection', function connection(ws) {
    console.log('WebSocket client connected');

    ws.on('close', function close() {
        console.log('WebSocket client disconnected');
    });
});


// if you see this you are good to go and you dont ever have to look at this again
console.log("WebSocket server started on ws://0.0.0.0:5001");
