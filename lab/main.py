from pydantic import BaseModel
from fastapi import FastAPI, Header, HTTPException
from typing import Optional

app = FastAPI(
    title="SentinelAPI Security Lab",
    description="Controlled API security testing environment",
    version="0.1.0"
)

# Simulated authentication tokens
TOKENS = {
    "alice-token": "alice",
    "bob-token": "bob"
}

# Simulated account database
ACCOUNTS = {
    101: {
        "account_id": 101,
        "owner": "alice",
        "balance": 50000
    },
    202: {
        "account_id": 202,
        "owner": "bob",
        "balance": 75000
    }
}
class AccountCreate(BaseModel):
    account_id: int
    owner: str
    balance: int

def authenticate(authorization: Optional[str]):
    """Identify the user from the supplied bearer token."""

    if not authorization:
        raise HTTPException(
            status_code=401,
            detail="Missing authentication token"
        )

    scheme, separator, token = authorization.partition(" ")

    if not separator or scheme.lower() != "bearer":
        raise HTTPException(
            status_code=401,
            detail="Invalid authorization format"
        )

    username = TOKENS.get(token)

    if username is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication token"
        )

    return username


@app.get("/")
def home():
    return {"message": "SentinelAPI Security Lab is running"}


@app.get("/vulnerable/accounts/{account_id}")
def vulnerable_account(
    account_id: int,
    authorization: Optional[str] = Header(default=None)
):
    username = authenticate(authorization)

    account = ACCOUNTS.get(account_id)

    if account is None:
        raise HTTPException(status_code=404, detail="Account not found")

    # INTENTIONAL VULNERABILITY:
    # Authentication exists, but ownership is never checked.

    return {
        "authenticated_user": username,
        "account": account
    }


@app.get("/secure/accounts/{account_id}")
def secure_account(
    account_id: int,
    authorization: Optional[str] = Header(default=None)
):
    username = authenticate(authorization)

    account = ACCOUNTS.get(account_id)

    if account is None:
        raise HTTPException(status_code=404, detail="Account not found")

    # Proper object-level authorization check
    if account["owner"] != username:
        raise HTTPException(
            status_code=403,
            detail="You are not authorized to access this account"
        )

    return {
        "authenticated_user": username,
        "account": account
    }

@app.post("/accounts")
def create_account(account: AccountCreate):
    return {
        "message": "Account received successfully",
        "account": account
    }