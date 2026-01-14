from channels.generic.websocket import AsyncWebsocketConsumer
import json


class ProjectConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.project_id = self.scope["url_route"]["kwargs"]["project_id"]
        self.group_name = f"project_{self.project_id}"

        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )

    # ========= EVENTS =========

    async def task_created(self, event):
        await self.send(text_data=json.dumps({
            "type": "task_created",
            "task": event["task"]
        }))

    async def task_status_changed(self, event):
        await self.send(text_data=json.dumps({
            "type": "task_status_changed",
            "task": event["task"]
        }))
    async def user_added(self, event):
        await self.send(text_data=json.dumps({
            "type": "user_added",
            "user": event["user"]
        }))
