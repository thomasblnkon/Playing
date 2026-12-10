from dotenv import load_dotenv
from openai import OpenAI
import requests
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
#from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.checkpoint.postgres import PostgresSaver
import os
import truststore

truststore.inject_into_ssl()
load_dotenv()

DB_URI = os.getenv("SUPABASE_DB_URI")

def get_weather(city: str):
    """Get the weather for a given city."""
    api_key = os.getenv("OPENWEATHER_API_KEY")
    base_url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": city,
        "appid": api_key,       
        "units": "metric"
    }
    respone = requests.get(base_url, params=params)
    data = respone.json()
    # Here you would normally use the API key to fetch the weather from OpenWeather
    return data

def get_user_location():
    """Get the user's location."""
    response = requests.get("https://ipapi.co/json/", headers={"User-Agent": "Mozilla/5.0"})
    data = decode_json("ipapi", response)
    data = response.json()
    return data["city"]


if __name__ == "__main__":

    #with SqliteSaver.from_conn_string('checkpoint.db') as checkpointer:
    with PostgresSaver.from_conn_string(DB_URI) as checkpointer:
        checkpointer.setup()
        llm = ChatOpenAI(model="gpt-5.1")
        agent = create_agent(
            model = llm,
            tools=[get_weather, get_user_location],
            checkpointer=checkpointer
            )

        while True:
            user_query = input("Enter your query: ")
            response = agent.invoke(
                {"messages": [{"role": "user", 
                            "content": user_query}]},
                            {"configurable": {"thread_id": "2"}})
            print(response["messages"][-1].content)

