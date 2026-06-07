import os
from dotenv import load_dotenv
from pathlib import Path
from azure.identity import CertificateCredential
from azure.ai.projects import AIProjectClient
from openai import AzureOpenAI, OpenAI
from azure.identity import get_bearer_token_provider

from env_utils import load_azdenv, get_deployment_name, get_openai_services_url

import base64
import json

def decode_jwt(token):
    header, payload, signature = token.split(".")
    padded = payload + "=" * (-len(payload) % 4)
    decoded = base64.urlsafe_b64decode(padded)
    return json.loads(decoded)

# load the .env file from root dir of this project
# load_dotenv(override=True, dotenv_path="./local/.env") # override any Environment variable, avoid tenants confusions
load_azdenv()

# 1. Configuration
#RESOURCE_GROUP_NAME = os.getenv("RESOURCE_GROUP")
TENANT_ID = os.getenv("AZURE_TENANT_ID")
print(f"using TENANT_ID: '{TENANT_ID}'")
SUBSCRIPTION_ID = os.getenv("AZURE_SUBSCRIPTION_ID")
print(f"using SUBSCRIPTION_ID: '{SUBSCRIPTION_ID}'")
CLIENT_ID = os.getenv("AZURE_CLIENT_ID") # The ID for 'cdr-foundry-client'
print(f"using CLIENT_ID: '{CLIENT_ID}'")

CERT_PATH = Path(r"C:\Carlo\Azure\certAuth\local\certs\azure\clientcert_token.pem")
print(f"using certificate from: '{CERT_PATH}'")
print(f"AZURE_CLIENT_CERT_PATH: '{os.getenv("AZURE_CLIENT_CERT_PATH")}'")

PROJECT_ENDPOINT = os.getenv("AZURE_AI_PROJECT_ENDPOINT")     
print(f"Project Endpoint: '{PROJECT_ENDPOINT}'")
                    
# 2. Initialize the Certificate Credential
# This PEM contains both your RSA Private Key and Client Cert
# This automatically finds the RSA Private Key and the Certificate inside the file
credential = CertificateCredential(
    tenant_id=TENANT_ID,
    client_id=CLIENT_ID,
    certificate_path=CERT_PATH
)
print(f"Credential: {credential}")
# token = credential.get_token("https://cognitiveservices.azure.com/.default")
# print(f"token={token}")
# claims = decode_jwt(token.token)
# print(claims)
# print("App ID:", claims.get("appid"))
# print("Object ID:", claims.get("oid"))
# print("Tenant ID:", claims.get("tid"))

token_provider = get_bearer_token_provider(credential, "https://cognitiveservices.azure.com/.default")

endpoint = get_openai_services_url() # using OpenAI base_url: 'https://ai-account-vgpjg7gnjfkfa.services.ai.azure.com/openai/v1'
print(f"using Azure Services base_url: '{endpoint}'")
print(f"using Azure Services base_url: '{"https://ai-account-vgpjg7gnjfkfa.services.ai.azure.com/openai/v1"}'")
print(f"using OpenAI base_url: '{os.environ["AZURE_AI_OPENAI_SERVICE_ENDPOINT"]}'")
print(f"NOT using as base_url: '{os.environ["AZURE_AI_OPENAI_ENDPOINT"]}'")
client = OpenAI(
    base_url=endpoint,
    api_key=token_provider
)
print(f"Client: {client}")
print(f"Client: {client._client}")

MODEL_DEPLOYMENT = get_deployment_name()
print(f"using deployment: '{MODEL_DEPLOYMENT}'")
response = client.responses.create(
    model=MODEL_DEPLOYMENT,
    input="List of past capitals of Brazil, and the years they were the capitals?",
)

msg = response.output[1]  # ResponseOutputMessage
text = "".join(part.text for part in msg.content)
print(text)
print()
import json
print(json.dumps(response.model_dump(), indent=2))
print()
print({
    "id": response.id,
    "model": response.model,
    "created_at": response.created_at,
    "text": "".join(
        part.text for part in response.output[1].content
        if hasattr(part, "text")
    )
})

