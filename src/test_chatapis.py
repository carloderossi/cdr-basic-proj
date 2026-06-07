from openai import OpenAI
from azure.identity import DefaultAzureCredential, get_bearer_token_provider, InteractiveBrowserCredential
from dotenv import load_dotenv
from env_utils import load_azdenv, get_deployment_name
import os

################## Completion APIs
load_azdenv()

endpoint = os.environ["AZURE_AI_OPENAI_ENDPOINT"]
print(f"OPENAI ENDPOINT='{endpoint}'")
deployment_name = get_deployment_name() # "o4-mini"
tenantid = os.environ["AZURE_TENANT_ID"]
print(f"tenantid = {tenantid}")
# credential = InteractiveBrowserCredential(
#     tenant_id=tenantid
# )
credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")

client = OpenAI(
    base_url=endpoint,
    api_key=token_provider
)

completion = client.chat.completions.create(
    model=deployment_name,
    messages=[
        {
            "role": "user",
            "content": "List of past capitals of Brazil, and the years they were the capitals?",
        }
    ],
)

msg = completion.choices[0].message
print(msg.content)
print()
import pprint
pprint.pprint(msg.__dict__)
