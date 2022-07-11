import requests
from decouple import config

def get_linkedin_company_data(data):
    headers = {
        "Content-Type": "application/json",
        "x-rapidapi-host": "linkedin-company-data.p.rapidapi.com",
        "x-rapidapi-key": config("RAPIDAPI_KEY_INFO", default=''),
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

    response = {
        'status' : api_res.status_code,
        'content' : api_res.content
    }

    return response

def get_linkedin_company_list(compnay_name):
    headers = {
        "content-type": "application/json",
        "X-RapidAPI-Host": "linkedin-profiles-and-company-data.p.rapidapi.com",
        "X-RapidAPI-Key": config("RAPIDAPI_KEY_LIST", default='')
    }

    payload = {
	"keyword": f"{compnay_name}",
	"search_type": "companies",
	"location": "",
	"size": "11-50",
	"per_page": 20,
	"offset": 0
    } 

    api_res = requests.post(
        "https://linkedin-profiles-and-company-data.p.rapidapi.com/linkedin-search",
        headers=headers,
        json=payload, 
    )

    response = {
        'status' : api_res.status_code,
        'content' : api_res.content
    }

    return response 


def get_linkedin_company_list_with_iscraper(compnay_name):
    headers =  {
        "content-type": "application/json",
        "x-api-key": config("ISCRAPER_API_KEY", default='')
    }
    payload =  {
        "keyword": f"{compnay_name}",
        "search_type": "companies",
        "per_page": 20,
        "offset": 0    
    }
    api_res = requests.post(
        "https://api.iscraper.io/v2/linkedin-search",
        headers=headers,
        json=payload, 
    )

    response = {
        'status' : api_res.status_code,
        'content' : api_res.content
    }

    return response 