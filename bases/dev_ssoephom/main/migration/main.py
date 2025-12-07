from dotenv import dotenv_values
from pathlib import Path
from alembic.config import Config
from alembic import command

from dev_ssoephom.coa.entity import Base as coa_metadata

Metadata = [
    coa_metadata.metadata,
]


class MigrationHandler:

    def __init__(self):
        # Read the environtment values and overried database config from environtment variables
        # TODO: Need tested in build version
        env_path = Path(__file__).parents[1]
        self.ENV_VAR = dotenv_values(
            env_path.joinpath(".env.example")
        )  # Get the default from .env example
        self.ENV_VAR = dotenv_values(env_path.joinpath(".env"))  # Override the value

        alembic_config_path = Path(__file__).parent / "alembic.ini"
        self.alembic_config = Config(alembic_config_path)

        self.alembic_config.set_main_option(
            "sqlalchemy.url",
            f"postgresql://{self.ENV_VAR['DB_USER']}:{self.ENV_VAR['DB_PASS']}@localhost/{self.ENV_VAR['DB_NAME']}",
        )

        self.alembic_config.set_main_option(
            "script_location", Path(__file__).parent.joinpath("alembic").as_posix()
        )

    def main(self):
        print("The migration file loaded with configuration: ")
        print(self.ENV_VAR)

    def migrate(self):
        print("Migrating ...")
        command.upgrade(self.alembic_config, "heads")

    def rollback(self):
        print("Rollback ...")
        command.downgrade(self.alembic_config, "-1")

    def generate(self, commit_msg):
        print("Check entity changes ...")
        print("Generating migration with msg: " + commit_msg)
        command.revision(self.alembic_config, commit_msg, True)


# Run
# Run migration command
# TODO: Add argparse
def run(args):
    migrationHandler = MigrationHandler()
    command = args[0]
    if command == "version":
        migrationHandler.main()
    elif command == "sync":
        migrationHandler.migrate()
    elif command == "rollback":
        migrationHandler.rollback()
    elif command == "generate-migration":
        migrationHandler.generate(commit_msg=args[1])
