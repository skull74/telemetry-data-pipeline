import os
import shutil
import subprocess
import sys
from pathlib import Path

from database import database_settings


def main():
    dbt = shutil.which("dbt", path=str(Path(sys.executable).parent)) or shutil.which("dbt")
    if dbt is None:
        raise SystemExit("Install requirements.txt in this Python environment first.")

    environment = os.environ.copy()
    settings = database_settings()
    environment["DBT_ENV_SECRET_DB_PASSWORD"] = settings.pop("DB_PASSWORD")
    environment.update(settings)
    arguments = sys.argv[1:] or ["build"]
    return subprocess.run(
        [dbt, *arguments, "--profiles-dir", "."],
        cwd=Path(__file__).with_name("dbt"),
        env=environment,
        check=False,
    ).returncode


if __name__ == "__main__":
    raise SystemExit(main())
