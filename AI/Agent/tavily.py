from langchain_tavily import TavilySearch
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
from pprint import pprint

load_dotenv()

queries = ["coffee health benefits", "organic coffe benefits studies", "coffe antioxidants wellness"]

def search_for_articels(queries):
    tavily_search = TavilySearch(
        max_results=5,
        topic="news",
        search_depth="basic",
        time_range="week",
        include_raw_content=False,
        )
    all_results = []
    for query in queries:
        results = tavily_search.invoke(query)
        all_results.append(results)
    pprint(all_results)
    return all_results



output = search_for_articels(queries)
pprint(output)