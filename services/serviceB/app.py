import requests

def get_data():
    response = requests.get("https://api.github.com")
    return response.json()

if __name__ == "__main__":
    print(get_data())
