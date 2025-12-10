# users/consumers.py

from channels.generic.websocket import AsyncWebsocketConsumer
import json

class LiveDataConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # Accept the WebSocket connection
        await self.accept()
        
        # Optional: Add the client to a group if you want to broadcast to multiple clients
        await self.channel_layer.group_add("live_data_group", self.channel_name)
    
    async def disconnect(self, close_code):
        # Optional: Remove from the group when disconnecting
        await self.channel_layer.group_discard("live_data_group", self.channel_name)
    
    # Function to send data to WebSocket (will be called by another part of the backend)
    async def send_live_data(self, event):
        # Send the actual data to the WebSocket
        data = event["data"]
        await self.send(text_data=json.dumps(data))
