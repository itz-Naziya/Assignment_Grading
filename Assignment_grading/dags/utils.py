import requests

def api_request(method, endpoint, payload=None):
    """
    Standardized API utility for Airflow DAGs to communicate with the Student Portal backend.
    """
    url = f"http://localhost:8000/{endpoint.lstrip('/')}"
    headers = {"Content-Type": "application/json"}
    
    print(f"Executing {method} request to {url}")
    
    if method.upper() == "GET":
        response = requests.get(url, headers=headers)
    elif method.upper() == "POST":
        response = requests.post(url, headers=headers, json=payload)
    else:
        raise ValueError(f"Unsupported method: {method}")
    
    if response.status_code != 200:
        raise Exception(f"API Error ({response.status_code}): {response.text}")
    
    return response.json()
