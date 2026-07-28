import requests
import os
from dotenv import load_dotenv

load_dotenv()


API_KEY =os.getenv("AVIATION_API_KEY")


def search_flights(query):
    url = "http://api.aviationstack.com/v1/flights"
    
    params = {
        "access_key":API_KEY,
        # max 5 result 
        "limit":5
    }
    
    response = requests.get(url,params=params)
    # so it will look like 
    # http://api.aviationstack.com/v1/flights?access_key=api_key&limit=5
    
    # converting the output in json format
    data = response.json()
    
    
    flights = []
    
    if "data" in data:
        # loops thru the first 5 flights records in the data["data"]
        for flight in data["data"][:5]:
            
            # airline to extrac airline data  # Then:
            # .get("name", "Unknown")
            # If airline name missing:
            # use "Unknown"
            airline = flight.get("airline",{}).get("name" , "unknown")
            
            departure = flight.get("departure",{}).get("airport" ,"unknown")
            
            arrival = flight.get("arrival",{}).get("airport" ,"unknown")
            
            status = flight.get("flight_status","unknown")
            
            
            flights.append(
                f"""
                airpline:{airline}
                departure:{departure}
                arrival:{arrival}
                status:{status}"""
            )
            
            return "\n\n".join(flights)