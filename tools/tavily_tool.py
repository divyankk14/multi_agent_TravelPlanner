from tavily import TavilyClient
import os
from dotenv import load_dotenv

load_dotenv()


client = TavilyClient(
    api_key=os.getenv("TAVILY_API_KEY")
)

# Function for searching the web using Tavily
def tavily_search(query):
    response = client.search(
        query=query,
        max_results=5
    )
    results = []  
    # Loop through every search result one-by-one
    # enumerate(..., 1)
    # gives:
    # i = numbering (1,2,3...)
    # r = actual search result dictionary
    # Example:
    # i = 1
    # r = {
    #   "title": "Python Tutorial",
    #   "url": "https://python.org",
    #   "content": "Learn Python..."
    # }
    for i, r in enumerate(response["results"], 1):

        # r.get("title", "Unknown")
        # Try to get title
        # If title missing:
        # use "Unknown"
        title = r.get("title", "Unknown")
        # Get website URL
        # If missing:
        # use empty string ""
        url = r.get("url", "")
        # Get short content/snippet
        # Example:
        # "Python is a programming language..."
        # .strip()
        # removes extra spaces/newlines
        snippet = r.get("content", "").strip()
        # If snippet is too long
        # Example:
        # 1000 characters
        # shorten it to 300 characters
        if len(snippet) > 300:
            # snippet[:300]
            # → take first 300 characters
            # .rsplit(" ", 1)[0]
            # → avoid cutting words in middle
            # + "..."
            # → show text continues
            snippet = (
                snippet[:300]
                .rsplit(" ", 1)[0]
                + "..."
            )
        # Create formatted result text
        # Example:
        # 1. Python Tutorial
        #    https://python.org
        #    Learn Python easily...
        results.append(
            f"{i}. **{title}**\n   {url}\n   {snippet}"
        )
    # Combine all list items into one big string
    return "\n\n".join(results)
    
    