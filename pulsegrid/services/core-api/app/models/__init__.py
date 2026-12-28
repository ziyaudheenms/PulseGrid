#here in unified way, we will import all the models, so that they can be refered in the alembic migrations
from app.models.items import Item
from app.models.final_collections import FinalCollection
from app.models.scopes import Scope

__all__ = ["Item", "FinalCollection", "Scope"]