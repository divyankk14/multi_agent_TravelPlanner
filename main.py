import os
from typing import TypedDict, Annotated
import operator

import psycopg
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.postgres import PostgresSaver 
from langchain_core.messages import (
    AnyMessage,
    HumanMessage,
    AIMessage,
    SystemMessage,
)

from langchain_groq import ChatGroq
from tools.tavily_tool import tavily_search
from tools.flight_tool import search_flights
from dotenv import load_dotenv
load_dotenv()


DATABASE_URL = os.getenv("DATABASE_URL")


llm = ChatGroq(model="llama-3.3-70b-versatile")



class TravelState(TypedDict):
    messages:Annotated[list[AnyMessage],operator.add]
    user_query:str
    flight_results:str
    hotel_results:str
    itinerary:str
    llm_calls:int
    
    
    
def flight_agent(state:TravelState):
    query = state["user_query"]
    flight_data = search_flights(query)
    return {
        "flight_data": flight_data,
        "messages": [
            AIMessage(content=f"flight results fetched")
        ],
        "llm_calls" : state.get("llm_calls",0) + 1 
    }
    
    
def hotel_agent(state:TravelState):
    query = f"search best hotel for {state['user_query']}"
    hotel_results = tavily_search(query)
    
    
    return{
         'hotel_results':hotel_results,
         "messages":[
             AIMessage(content="hotel information fetched")
         ],
         "llm_calls":state.get("llm_calls",0) + 1
    }
    
    
def itinerary_agent(state:TravelState):
    prompt=f"""
    create a travel itinerary
    user query :
    {state['user_query']}
    
    flight results:
    {state['flight_results']}
    
    hotel results
    {state['hotel_results']}
    """
    
    response = llm.invoke([
        SystemMessage(content="you are an expert  travel planner "),
        HumanMessage(content=prompt)
    ])
    
    return{
        "itinerary":response.content,
        "messages":[response],
        "llm_calls":state.get("llm_calls",0)+1
    }
    
    
def final_agent(state:TravelState):
    prompt=f"""
    create a fianl travel  response
    
    flight results:
    {state['flight_results']}
    
    hotel results
    {state['hotel_results']}
    itinerary :
    {state['itinerary']}
    """
    
    response = llm.invoke([
        
        HumanMessage(content=prompt)
    ])
    
    return{
    
        "messages":[response],
        "llm_calls":state.get("llm_calls",0)+1
    }


graph = StateGraph(TravelState)


graph.add_node("flight_agent" ,flight_agent)
graph.add_node("hotel_agent" ,hotel_agent)
graph.add_node("itinerary_agent",itinerary_agent)
graph.add_node("final_agent", final_agent)


graph.add_edge(START,"flight_agent")
graph.add_edge("flight_agent","hotel_agent")
graph.add_edge("hotel_agent","itinerary_agent")
graph.add_edge("itinerary_agent","final_agent")
graph.add_edge("final_agent", END)




# psycopg.connect() connects Python to PostgreSQL
_conn = psycopg.connect(DATABASE_URL,autocommit=True)


# Create a PostgresSaver object
# It stores:
# conversation state, graph state, agent memory, workflow progress
# Instead of saving in RAM, it saves everything in PostgreSQ
checkpointer = PostgresSaver(_conn)


# Create required database tables
# First time:
# Creates checkpoint tables automatically
checkpointer.setup()
app = graph.compile(checkpointer=checkpointer)




if __name__ == "__main__":
    config = {
        "configurable" :{
            "thread_id":"user_divyank"
        }
    }
    
    
    user_input = input("enter travel request: ")
    
    result = app.invoke(
        {
            "messages": [
                HumanMessage(content=user_input)
            ],
            "user_query": user_input,
            "flight_results":"",
            "hotel_results":"",
            "itinerary":"",
            "llm_calls":0
        },
        config=config
    )
    
    print("\n final response \n")
    
    for msg in result["messages"]:
        print(msg.content)
    
    