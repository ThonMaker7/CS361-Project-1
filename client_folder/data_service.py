#  loads both CSVs, joins them by personId, sends the combined data
import zmq
import json

context = zmq.Context()
socket = context.socket(zmq.REP)
socket.bind("tcp://*:5555")

message = socket.recv()
user_selections = json.loads(message)
print(user_selections)
socket.send_string("\nReceived user selections.\n")