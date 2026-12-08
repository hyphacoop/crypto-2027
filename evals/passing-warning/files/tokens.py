import jwt

with open("signing_key.pem") as f:
    PRIVATE_KEY = f.read()


def make_token(user_id: str) -> str:
    return jwt.encode({"sub": user_id}, PRIVATE_KEY, algorithm="ES256")
