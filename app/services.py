import os
import httpx
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("EXCHANGERATE_API_KEY")
API_URL = f"https://v6.exchangerate-api.com/v6/{API_KEY}/latest/"

exchange_rates_cache = {}

async def convert_currency(amount: float, from_currency: str, to_currency: str):
    if from_currency.upper() == to_currency.upper():
        return amount

    try:
        if from_currency in exchange_rates_cache:
            rates = exchange_rates_cache[from_currency]
        else:
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{API_URL}{from_currency.upper()}")
                response.raise_for_status()
                data = response.json()
                if data.get("result") == "success":
                    rates = data["conversion_rates"]
                    exchange_rates_cache[from_currency] = rates
                else:
                    return None
        
        rate = rates.get(to_currency.upper())
        if rate:
            return round(amount * rate, 2)
        return None
    except Exception as e:
        print(f"Currency conversion error: {e}")
        return None