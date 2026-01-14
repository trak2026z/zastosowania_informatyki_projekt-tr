from django.urls import re_path
from core.consumers import ProjectConsumer, UserConsumer

websocket_urlpatterns = [
    re_path(r"ws/projects/(?P<project_id>\d+)/$", ProjectConsumer.as_asgi()),
    re_path(r"ws/user/$", UserConsumer.as_asgi()),
]
