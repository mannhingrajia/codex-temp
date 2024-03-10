//  a zmq subscriber that reads from zmq and publishes over websocket to react.
//  react apps can't directly read from zmq, so we need to use this server to bridge the gap.

// zmq subscriber initialized here
var zmq = require("zeromq"),
  sock = zmq.socket("sub");

// ws server initialized here to send data to react
const WebSocket = require('ws');
const wss = new WebSocket.Server({ port: 6002 });
let currentData = {};

let count = 0;
sock.bindSync(`tcp://*:6001`, (err) => { // bind fails because we don't wait for bind or smth, bindSync works
  if (err) throw err;
  console.log(`ZeroMQ publisher bound to port 6001`);
});
sock.subscribe("");

sock.on('message', function(message) {
    try {
        count += 1;
        currentData = JSON.parse(message);
        const image_count = {"image_count": count};
        currentData.image_count = count;
        wss.clients.forEach(function each(client) {
            if (client.readyState === WebSocket.OPEN) {
                client.send(JSON.stringify(currentData));
            }
        });

        const fs = require('fs');
        const image_rcvd = Buffer.from(currentData.composite_image, 'base64');
        const filename = `build/input${count}.png`;
        fs.writeFile(filename, image_rcvd, function(err) {
          if (err) {
            console.log('Error:', err);
          } else {
            console.log('Image saved');
          }
        });
        delete currentData.composite_image;
        console.log(currentData);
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
console.log("WebSocket server started on ws://0.0.0.0:6002");