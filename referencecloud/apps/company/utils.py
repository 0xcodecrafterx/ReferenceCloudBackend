import requests
from decouple import config

from referencecloud.apps.company.models import Company


def get_linkedin_company_data(data):
    headers = {
        "Content-Type": "application/json",
        "x-rapidapi-host": "linkedin-company-data.p.rapidapi.com",
        "x-rapidapi-key": config("RAPIDAPI_KEY_INFO", default=""),
    }
    payload = {"liUrls": [f"https://www.linkedin.com/company/{data}/"]}
    api_res = requests.post(
        "https://linkedin-company-data.p.rapidapi.com/linkedInCompanyData",
        headers=headers,
        json=payload,
    )

    response = {"status": api_res.status_code, "content": api_res.content}

    return response


def get_linkedin_company_list(compnay_name):
    headers = {
        "content-type": "application/json",
        "X-RapidAPI-Host": "linkedin-profiles-and-company-data.p.rapidapi.com",
        "X-RapidAPI-Key": config("RAPIDAPI_KEY_LIST", default=""),
    }

    payload = {
        "keyword": f"{compnay_name}",
        "search_type": "companies",
        "location": "",
        "size": "11-50",
        "per_page": 20,
        "offset": 0,
    }

    api_res = requests.post(
        "https://linkedin-profiles-and-company-data.p.rapidapi.com/linkedin-search",
        headers=headers,
        json=payload,
    )

    response = {"status": api_res.status_code, "content": api_res.content}

    return response


def get_linkedin_company_list_with_iscraper(compnay_name):
    headers = {
        "content-type": "application/json",
        "x-api-key": config("ISCRAPER_API_KEY", default=""),
    }
    payload = {
        "keyword": f"{compnay_name}",
        "search_type": "companies",
        "per_page": 20,
        "offset": 0,
    }
    api_res = requests.post(
        "https://api.iscraper.io/v2/linkedin-search",
        headers=headers,
        json=payload,
    )

    response = {"status": api_res.status_code, "content": api_res.content}

    return response


def get_company_size(company_size):
    if "+" in company_size or not "-" in company_size:
        return {value: key for key, value in Company.Size.choices}[company_size]
    splited_value = [
        num.replace(",", "") if "," in num and len(num) < 6 else num
        for num in company_size.split(" ")[0].split("-")
    ]
    size = f"{splited_value[0]}-{splited_value[1]} employees"
    return {value: key for key, value in Company.Size.choices}[size]
