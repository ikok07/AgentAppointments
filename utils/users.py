from sqlalchemy import select
from sqlalchemy.orm import Session

from db import engine
from models import User
from utils.passwords import check_password


def parse_credentials(email: str, password: str):
    with Session(engine) as session:
        user = session.scalars(select(User).filter(User.email == email)).first()
        if not user:
            return None

        if not check_password(password, user.password):
            return None

        return user