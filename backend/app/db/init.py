from app.db.database import Base, engine
from app.db import models


async def init_database():
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
