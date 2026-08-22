import pycurl
print(pycurl.version)
print(pycurl.version_info())
# print(pycurl.versionversion_info("SSL_VERSION"))
# If you see "Schannel" → you're ready.
# If you see "OpenSSL/*" → you need to switch.
import io
import time
import json
from typing import Callable
import pycurl

import win32crypt

def list_certs(store_name, location=win32crypt.CERT_SYSTEM_STORE_CURRENT_USER):
    store = win32crypt.CertOpenStore(
        "MY",
        location,
    )
    print(f"\nCertificates in {store_name}:")
    for ctx in store.CertEnumCertificatesInStore():
        thumb = ctx.CertGetCertificateContextProperty(win32crypt.CERT_HASH_PROP_ID).hex().upper()
        # Get subject
        cert_info = ctx.CertGetCertificateContextProperty(win32crypt.CERT_SUBJECT_INFO_PROP_ID)
        print(f"Thumbprint: {thumb}")
        print(f"Subject   : {cert_info}")
        # Optionally check if key is present
        try:
            # Try acquiring key silently
            win32crypt.CryptAcquireCertificatePrivateKey(
                ctx,
                win32crypt.CRYPT_ACQUIRE_SILENT_FLAG | win32crypt.CRYPT_ACQUIRE_USE_CURRENT_USER_FLAG,
                None
            )
            print("Private key: accessible")
        except Exception:
            print("Private key: NOT accessible")
        print("-" * 40)

list_certs("CurrentUser\\My", win32crypt.CERT_SYSTEM_STORE_CURRENT_USER)
list_certs("LocalMachine\\My", win32crypt.CERT_SYSTEM_STORE_LOCAL_MACHINE)

class TpmMtlTokenProvider:
    """
    Callable that returns a Bearer token obtained via mutual TLS
    using a TPM-protected certificate from the Windows certificate store.
    """
    def __init__(
        self,
        tenant_id: str,
        client_id: str,
        cert_identifier: str,   # e.g. "CurrentUser\\My\\CN_or_Thumbprint"
        scope: str,
    ):
        self.tenant_id = tenant_id
        self.client_id = client_id
        self.cert_identifier = cert_identifier
        self.scope = scope
        self.token = None
        self.expires_on = 0

    def __call__(self) -> str:
        # Refresh if token is missing or expires within 60 seconds
        if self.token and time.time() < self.expires_on - 60:
            return self.token

        url = f"https://login.microsoftonline.com/{self.tenant_id}/oauth2/v2.0/token"
        post_fields = (
            f"grant_type=client_credentials"
            f"&client_id={self.client_id}"
            f"&scope={self.scope}"
        )

        response_buffer = io.BytesIO()
        c = pycurl.Curl()

        try:
            c.setopt(c.URL, url)
            c.setopt(c.POSTFIELDS, post_fields)

            # --- The key part: use a client certificate from the Windows Store ---
            # This only works when libcurl uses the Schannel backend.
            # Format: "StoreLocation\\StoreName\\CertificateSubjectOrThumbprint"
            c.setopt(c.SSLCERT, self.cert_identifier)
            # ---------------------------------------------------------------

            # Optional: ensure we verify the server’s certificate
            c.setopt(c.SSL_VERIFYPEER, 1)
            # Windows store CA roots are used automatically with Schannel

            c.setopt(c.WRITEDATA, response_buffer)

            c.perform()

            resp_code = c.getinfo(c.RESPONSE_CODE)
            body = response_buffer.getvalue().decode("utf-8")

            if resp_code != 200:
                raise RuntimeError(
                    f"Token request failed with status {resp_code}: {body}"
                )

            token_data = json.loads(body)
            print(f"using token_data: '{token_data}'")            
            self.token = token_data["access_token"]
            print(f"using token: '{self.token}'")            
            self.expires_on = time.time() + int(token_data["expires_in"])
            print(f"token expires on: '{self.expires_on}'")            
            return self.token

        finally:
            c.close()

from openai import OpenAI
TENANT_ID = 'a5f0ccb1-b1de-4020-bb0e-c53e73b632e2'
print(f"using TENANT_ID: '{TENANT_ID}'")
SUBSCRIPTION_ID = '0e1a822e-ced5-48d8-bb92-5db61777267b'
print(f"using SUBSCRIPTION_ID: '{SUBSCRIPTION_ID}'")
CLIENT_ID = 'c9d3c8d0-3eee-4cac-81d6-5af9119e4504' # The ID for 'cdr-foundry-client'
print(f"using CLIENT_ID: '{CLIENT_ID}'")
CERT_ID   = "CurrentUser\My\CDR-Client@AzureIdentity" #"CDR-Client@AzureIdentity" # "B19B36A0DEEFA765E0D749B5F485C85FF1D32FB3" #"CurrentUser\\My\\CDR-Client@AzureIdentity"  # or thumbprint
ENDPOINT  = "https://ai-account-pippocdr.services.ai.azure.com/openai/v1"
MODEL     = "o4-mini"

provider = TpmMtlTokenProvider(TENANT_ID, CLIENT_ID, CERT_ID,
                               "https://cognitiveservices.azure.com/.default")

client = OpenAI(base_url=ENDPOINT, api_key=provider)

response = client.responses.create(
    model=MODEL,
    input="List of past capitals of Brazil, and the years they were the capitals?",
)