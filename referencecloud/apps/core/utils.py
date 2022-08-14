from referencecloud.apps.company.models import Company


def get_company_size(company_size):
    if "+" in company_size or not "-" in company_size:
        return {value: key for key, value in Company.Size.choices}[company_size]
    splited_value = [
        num.replace(",", "") if "," in num and len(num) < 6 else num
        for num in company_size.split(" ")[0].split("-")
    ]
    size = f"{splited_value[0]}-{splited_value[1]} employees"
    return {value: key for key, value in Company.Size.choices}[size]
