import os
import shutil

from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel

from agent import run_agent



app=FastAPI(
    title="Gemini Data Analyst API",
    version="1.0"
)



os.makedirs(
    "uploads",
    exist_ok=True
)



class Request(BaseModel):

    history:list[str]



@app.get("/")
def home():

    return {
        "status":"running"
    }



@app.post("/upload")
async def upload(
    file:UploadFile=File(...)
):

    path="uploads/"+file.filename


    with open(
        path,
        "wb"
    ) as f:

        shutil.copyfileobj(
            file.file,
            f
        )


    return {

        "uploaded":
        file.filename

    }



@app.post("/run")
async def run(
    req:Request
):

    result=await run_agent(
        req.history
    )

    return result