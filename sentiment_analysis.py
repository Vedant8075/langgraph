from langgraph.graph import StateGraph, START, END
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from typing import TypedDict, Annotated,Literal
from pydantic import BaseModel, Field
import os

load_dotenv()

model=ChatGoogleGenerativeAI(model='gemini-2.5-flash',
                             api_key=os.environ.get('GOOGLE_GEMINI_API_KEY'))

class SentimentSchema(BaseModel):
    sentiment:Literal['positive','negative']=Field(description='Sentiment of the text')


class DiagnosisSchema(BaseModel):
    issue_type: Literal["UX", "Performance", "Bug", "Support", "Other"] = Field(description='The category of issue mentioned in the review')
    tone: Literal["angry", "frustrated", "disappointed", "calm"] = Field(description='The emotional tone expressed by the user')
    urgency: Literal["low", "medium", "high"] = Field(description='How urgent or critical the issue appears to be')

structured_model = model.with_structured_output(SentimentSchema)
structured_model2 = model.with_structured_output(DiagnosisSchema)


class ReviewState(TypedDict):

    review: str
    sentiment: Literal["positive", "negative"]
    diagnosis: dict
    response: str


graph = StateGraph(ReviewState)

def find_sentiment(state: ReviewState):
    prompt = f'Analyze the sentiment of the following review and classify it as either positive or negative: \n {state["review"]}'
    output = structured_model.invoke(prompt)
    return {'sentiment': output.sentiment}

def check_sentiment(state: ReviewState) ->Literal['positive_response','run_diagnosis']:
    if state['sentiment'] == 'negative':
        return 'positive_response'
    else:
        return "run_diagnosis"

def positive_response(state: ReviewState):

    prompt = f"""Write a warm thank-you message in response to this review:
    \n\n\"{state['review']}\"\n
Also, kindly ask the user to leave feedback on our website."""
    
    response = model.invoke(prompt).content
    return {'response': response}  



def negative_response(state: ReviewState):
    diagnosis = state['diagnosis']
    prompt = f"""You are a support assistant.
The user had a '{diagnosis['issue_type']}' issue, sounded '{diagnosis['tone']}', and marked urgency as '{diagnosis['urgency']}'.
Write an empathetic, helpful resolution message.
"""
    response = model.invoke(prompt).content

    return {'response': response}
    

def run_diagnosis(state: ReviewState):
    prompt = f"""Diagnose this negative review:\n\n{state['review']}\n"
    "Return issue_type, tone, and urgency.
"""
    response = structured_model2.invoke(prompt)
    return {'diagnosis': response.model_dump()}



graph.add_node('find sentiment',find_sentiment)
graph.add_node('positive_response',positive_response)
graph.add_node('run_diagnosis',run_diagnosis)
graph.add_node('negative_response',negative_response)



graph.add_edge(START, 'find sentiment')
graph.add_conditional_edges("find_sentiment",check_sentiment)
graph.add_edge('positive_response', END)
graph.add_edge('run_diagnosis', 'negative_response')
graph.add_edge('negative_response', END)


workflow=graph.compile()

print(workflow.invoke({'review':"The app is slow and crashes frequently. I'm very frustrated with the performance."}))