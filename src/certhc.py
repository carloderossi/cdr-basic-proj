import os
from pathlib import Path
from azure.identity import CertificateCredential
from openai import OpenAI, AzureOpenAI
from azure.identity import get_bearer_token_provider

# 1. Configuration
TENANT_ID = 'a5f0ccb1-b1de-4020-bb0e-c53e73b632e2'
print(f"using TENANT_ID: '{TENANT_ID}'")
SUBSCRIPTION_ID = '5269dec2-963e-4469-b7bc-305ac357f7c2'
print(f"using SUBSCRIPTION_ID: '{SUBSCRIPTION_ID}'")
CLIENT_ID = 'c9d3c8d0-3eee-4cac-81d6-5af9119e4504' # The ID for 'cdr-foundry-client'
print(f"using CLIENT_ID: '{CLIENT_ID}'")

CERT_PATH = Path(r"C:\Carlo\Azure\certAuth\local\certs\azure\clientcert_token.pem")
print(f"using certificate from: '{CERT_PATH}'")
                  
# 2. Initialize the Certificate Credential
# This PEM contains both your RSA Private Key and Client Cert
# This automatically finds the RSA Private Key and the Certificate inside the file
credential = CertificateCredential(
    tenant_id=TENANT_ID,
    client_id=CLIENT_ID,
    certificate_path=CERT_PATH
)
print(f"Credential: {credential}")

token_provider = get_bearer_token_provider(credential, "https://cognitiveservices.azure.com/.default")

# from Foundry Page -- it contains SERVICES
endpoint = "https://ai-account-pippocdr.services.ai.azure.com/openai/v1"
deployment_name = "o4-mini"
print(f"using OpenAI base_url: '{endpoint}'")

# openai.NotFoundError: Error code: 404 - {'error': {'message': 'Could not obtain the account information.', 'type': 'invalid_request_error', 'param': None, 'code': None}}
client = OpenAI(
    base_url=endpoint,
    api_key=token_provider
)

# openai.NotFoundError: Error code: 404 - {'error': {'code': '404', 'message': 'Resource not found'}}
# 
# client = AzureOpenAI(azure_endpoint="https://ai-account-vgpjg7gnjfkfa.services.ai.azure.com/openai/v1", azure_ad_token_provider=token_provider, api_version="2024-10-21",)

print(f"using deployment: '{deployment_name}'")
response = client.responses.create(
    model=deployment_name,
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

