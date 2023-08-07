# mercury
The (Python) hub on the ground that reads data and images from the plane using ZMQ and distributes everything using Redis.

Redis is a really neat tool that acts as both a message broker and a database.
Previously, we wanted to use MQTT for message brokering and sharedmemory for image sharing,
but Redis allows both. It's a in-memory database, so it's very fast, and any process can then
read information from the database.

## Setup
See Codex's README/releases for how to run Mercury with everything else using Docker. 

To run Mercury by itself, you need to have Redis installed and running, and the rest of Codex's Poetry setup

Then, it's simply

`python mercury/main.py`
