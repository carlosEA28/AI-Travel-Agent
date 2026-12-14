import os

from fastapi import FastAPI


app = FastAPI(
    title=os.getenv("APP_NAME", "AI Travel Agent"),
    debug=os.getenv("DEBUG", "false").lower() in {"1", "true", "yes", "on"},

)
