from dotenv import dotenv_values
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


class _ConnManager:
    def __init__(self):
        """
        _file = load current directory
        _data = env values from .env.example and override value from .env
        """
        self._file = Path(__file__).parents[0]
        self._data = dotenv_values(self._file.joinpath(".env.example"))
        self._data = dotenv_values(self._file.joinpath(".env"))
        self._engine = create_engine(self.getDBPath(), echo=self.isDev())

    def isDev(self):
        return self._data.get("ENV") == "dev"

    def isProd(self):
        return not self.isDev()

    def get(self, key: str):
        return self._data.get(key)

    def getDBPath(self):
        return f"postgresql://{self.get('DB_USER')}:{self.get('DB_PASS')}@localhost/{self.get('DB_NAME')}"

    def getDBSession(self):
        """
        Return: `db`
        """
        return sessionmaker(autocommit=False, autoflush=False, bind=self._engine)


ConnectionManager = _ConnManager()
