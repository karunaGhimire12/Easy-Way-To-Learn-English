import httpx

DICTIONARY_API_URL="https://api.dictionaryapi.dev/api/v2/entries/en"

async def fetch_word_from_api(word:str):
    url=f"{DICTIONARY_API_URL}/{word}"

    try:


        async with httpx.AsyncClient(timeout=10.0) as client:
            response=await client.get(url)

        if response.status_code==404:
            return None


        response.raise_for_status()
        return response.json()

    except httpx.TimeoutException:
        raise Exception("Dictionary API request timed out.")

    except httpx.RequestError:
        raise Exception("Unable to connect to Dictionary API.")

    except httpx.HTTPStatusError:
        raise Exception("Dictionary API returned an error.")