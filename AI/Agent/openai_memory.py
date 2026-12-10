from dotenv import load_dotenv
from openai import OpenAI
import requests
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
import os
import truststore

truststore.inject_into_ssl()
load_dotenv()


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
    api_key = os.getenv("IPAPI_KEY")
    if not api_key:
        raise RuntimeError("IPAPI_API_KEY is not set")
    response = requests.get(
        "https://api.ipapi.com/api/check",
        params={"access_key": api_key},
        timeout=15,
    )
    response.raise_for_status()
    data = response.json()
    if data.get("success") is False:
        raise RuntimeError(f"ipapi.com error: {data.get('error')}")
        #return data["city"]
    return data


#if __name__ == "__main__":

llm = ChatOpenAI(model="gpt-5.1")
agent = create_agent(
    model = llm,
    tools=[get_weather, get_user_location],
    #checkpointer=InMemorySaver()
    )

#via app.py script now ( flask )
   #while True:
   #    user_query = input("Enter your query: ")
   #    response = agent.invoke(
   #        {"messages": [{"role": "user", 
   #                    "content": user_query}]},
   #                    {"configurable": {"thread_id": "1"}})
   #    print(response["messages"][-1].content)

