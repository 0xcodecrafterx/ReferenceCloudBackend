import requests
from decouple import config

def get_linkedin_data_from_rapid_api(data):
    headers = {
        "Content-Type": "application/json",
        "x-rapidapi-host": "linkedin-company-data.p.rapidapi.com",
        "x-rapidapi-key": config("RAPIDAPI-KEY", default=''),
    }
    payload = {
        'liUrls' : [
               f"https://www.linkedin.com/company/{data}/"
        ]
    }
    api_res = requests.post(
        "https://linkedin-company-data.p.rapidapi.com/linkedInCompanyData",
        headers=headers,
        json=payload
    )

    return api_res.content
