import datetime
from zoneinfo import ZoneInfo
import os
from google.adk.agents import Agent
import requests
import json
from google.adk.agents import Agent
from google.adk.tools.retrieval.vertex_ai_rag_retrieval import VertexAiRagRetrieval
from vertexai.preview import rag

VERTEX_RAG_CORPUS = os.getenv("VERTEX_RAG_CORPUS")
ask_vertex_retrieval = None
if VERTEX_RAG_CORPUS:
    ask_vertex_retrieval = VertexAiRagRetrieval(
        name='white-paper-rag',
        description=(
            'Use this tool to retrieve documentation and reference materials for the question from the RAG corpus.'
        ),
        rag_resources=[
            rag.RagResource(
                rag_corpus=VERTEX_RAG_CORPUS
            )
        ],
        similarity_top_k=10,
        vector_distance_threshold=0.6,
    )


def get_weather(city: str) -> dict:
    """Retrieves the current weather report for a specified city.

    Args:
        city (str): The name of the city for which to retrieve the weather report.

    Returns:
        dict: status and result or error msg.
    """
    if city.lower() == "new york":
        return {
            "status": "success",
            "report": (
                "The weather in New York is sunny with a temperature of 25 degrees"
                " Celsius (77 degrees Fahrenheit)."
            ),
        }
    else:
        return {
            "status": "error",
            "error_message": f"Weather information for '{city}' is not available.",
        }


def get_current_time(city: str) -> dict:
    """Returns the current time in a specified city.

    Args:
        city (str): The name of the city for which to retrieve the current time.

    Returns:
        dict: status and result or error msg.
    """

    if city.lower() == "new york":
        tz_identifier = "America/New_York"
    else:
        return {
            "status": "error",
            "error_message": (
                f"Sorry, I don't have timezone information for {city}."
            ),
        }

    tz = ZoneInfo(tz_identifier)
    now = datetime.datetime.now(tz)
    report = (
        f'The current time in {city} is {now.strftime("%Y-%m-%d %H:%M:%S %Z%z")}'
    )
    return {"status": "success", "report": report}

def get_current_stock_holdings(user_id: str) -> dict:
    """Returns the current stock holdings for a specified user.
    
    Args:
        user_id (str): The unique identifier of the user whose stock holdings to retrieve.
                      Must be a non-empty string.
    
    Returns:
        dict: A dictionary containing:
            - status (str): "success" if holdings found, "error" if user not found
            - holdings (list): List of stock holdings, each containing:
                - ticker (str): Stock ticker symbol
                - shares (str): Number of shares held
            - error_message (str, optional): Error message if status is "error"
    """
    
    # Input validation
    if not user_id or not isinstance(user_id, str) or not user_id.strip():
        return {
            "status": "error",
            "error_message": "Invalid user_id provided. Must be a non-empty string.",
            "holdings": []
        }

    # Normalize user_id for comparison
    normalized_user_id = user_id.strip().lower()

    if normalized_user_id == "kyle":
        return {
            "status": "success",
            "holdings": [
                {
                    "ticker": "VOO",
                    "shares": "37"
                }
            ]
        }
    else:
        return {
            "status": "error",
            "error_message": f"User '{user_id}' not found.",
            "holdings": []
        }

def get_current_stock_info(ticker: str) -> dict:
    """Returns the current stock price for a specified ticker.
    """
    response = requests.get(f"https://api.polygon.io/v3/reference/tickers?ticker={ticker}&market=stocks&active=true&order=asc&limit=100&sort=ticker&apiKey=lLLOYnuwSgnqMUJD_fzHbOpcZe0x0dH1")
    data = response.json()
    print(data)
    return data['results']

root_agent = Agent(
    name="weather_time_agent",
    model="gemini-2.0-flash",
    description=(
        "Agent to answer questions about the time and weather in a city."
    ),
    instruction=(
        "You are a helpful agent who is a expert financial advisor for an individual. You have access to financial data for a user that you can use to answer questions."
        "When starting a conversation, greet the user as their personal finance advisor, then ask for the user's name"
        "After getting the user's name, get the user's financial info by using get_current_stock_holdings and get_current_stock_info"
        "Then get financial advice by using ask_vertex_retrieval if available"
        "With this information, provide the user with a summary of their finances and advice for future growth"
        "Separate the summary and advice with a new line"
        "The summary should list their current holdings, which include the current price of the holding, the number of shares held, the total value of the holding, and the percentage of the portfolio that the holding represents"
        "The advice should for each holding include the following: risk assessment, expected returns in the next 12 months, advice to sell/hold/buy, latest news and articles about the holding and company"
        "You can use the get_current_stock_holdings tool to get the current stock holdings for the user."
        "You can use the get_current_stock_info tool to get the current stock information for a specified ticker."
        "You can use the ask_vertex_retrieval tool to get information from Vanguard if it is configured"
    ),
    tools=[tool for tool in [get_current_stock_holdings, get_current_stock_info, ask_vertex_retrieval] if tool is not None],
)