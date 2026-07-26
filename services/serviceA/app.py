import requests

def get_data():
    response = requests.get("https://api.github.com")
    return response.json()

print(get_data())