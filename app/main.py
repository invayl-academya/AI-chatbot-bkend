# print("welcome to AI fullstack chatbot with py + fastapi + react ")

from fastapi import FastAPI
from openai import OpenAI
from pydantic import BaseModel
from .database import Base , engine
from .routes import  auth
from .config import settings

app = FastAPI()


client = OpenAI(
    api_key = settings.openai_api_key
)



Base.metadata.create_all(bind=engine) #create table
app.include_router(auth.authRouter)


class ChatBody(BaseModel) :
    message :str

@app.get("/")
def read_root():
    return {"message": "Welcome to AI Fullstack Chatbot with Python, FastAPI, and React!"}


@app.post("/chat")
def chat(body : ChatBody) :
    response = client.responses.create(
        model="gpt-4o-mini" ,
        input = [
            {"role" :"system" , "content" : "you are health care AI assistant"} ,
            {"role" : "user" , "content" : body.message}
        ],
        max_output_tokens = 300
    )
    return response

    # return  response


