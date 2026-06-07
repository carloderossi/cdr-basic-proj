from openai import OpenAI
from azure.identity import DefaultAzureCredential, get_bearer_token_provider

from dotenv import load_dotenv
from env_utils import load_azdenv
import os

def extract_text(resp):
    for item in resp.output:
        if item.type == "message":  # ResponseOutputMessage
            return "".join(
                part.text for part in item.content
                if hasattr(part, "text")
            )
    return None


################## RESPONSES APIs
## load_dotenv(override=True, dotenv_path="./local/.env")
load_azdenv()
tenantid = os.environ["AZURE_TENANT_ID"]
print(f"tenantid = {tenantid}")

endpoint = os.environ["AZURE_OPENAI_ENDPOINT"]
deployment_name = "o4-mini"
token_provider = get_bearer_token_provider(DefaultAzureCredential(), "https://ai.azure.com/.default")

client = OpenAI(
    base_url=endpoint,
    api_key=token_provider
)

# @duration("decorated")
response = client.responses.create(
    model=deployment_name,
    input="List of past capitals of Brazil, and the years they were the capitals?",
    instructions="You are a helpful AI assistant that answers questions clearly and concisely.",
    # temperature=0.8,  # Higher temperature for more creativity
    # max_output_tokens=500,  # Limit response length
    reasoning={"effort": "low"}
    # reasoning={"generate_summary": "concise"}
)

#print(response)

text = extract_text(response)
print(text or "\n<no assistant message returned>\n")

print()

import json
print(json.dumps(response.model_dump(), indent=2))


# print(response)
# print(f"answer: {response.output[0]}")