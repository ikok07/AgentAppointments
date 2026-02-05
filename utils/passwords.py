import bcrypt


def hash_password(pwd: str):
    return str(bcrypt.hashpw(pwd.encode("utf-8"), bcrypt.gensalt()))

def check_password(entered_pwd: str, target_hash: str) -> bool:
    return bcrypt.checkpw(entered_pwd.encode("utf-8"), target_hash.encode("utf-8"))