#here in unified way, we will import all the models, so that they can be refered in the alembic migrations
from models.items import Item
from models.final_collections import FinalCollection
from models.scopes import Scope
from models.users import User, user_scopes

__all__ = ["Item", "FinalCollection", "Scope", "User", "user_scopes"]