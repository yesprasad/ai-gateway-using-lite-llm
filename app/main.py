'''
main.py - what does it do?
its the entry point of the fast api to spin up a server and expose the apis to users to call into it.
for example an api call at /health  would invoke a function that handles /health and returns a 'ok' response
consolidate all the api methods that are exposed here through fast api. individual api methods can exist in their own files.
'''

from fastapi import FastAPI
from app.api.health_api import health_router
from app.api.ask_api import ask_router
app = FastAPI(title="AI_Assistant")

app.include_router(health_router)
app.include_router(ask_router)


