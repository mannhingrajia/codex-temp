# mercury
The hub on the ground that reads from the plane using ZMQ and distributes everything using Redis.

Redis is a really neat tool that acts as both a message broker and a database.
Previously, we wanted to use MQTT for message brokering and sharedmemory for image sharing,
but Redis allows both. It's a in-memory database, so it's very fast, and any process can then
read information from the database.

![block diagram](images/microservices.png)

## Current setup
```
pip install -r requirements.txt
python main.py
```
