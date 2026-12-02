# -*- coding: utf-8 -*-
from datetime import datetime, timezone

from sqlalchemy.orm import DeclarativeBase


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Base(DeclarativeBase):
    """
    Classe base dos modelos do sistema.
    """
    pass
