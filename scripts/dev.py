#!/usr/bin/env python3
"""Inicialização e comandos locais, sem imprimir credenciais ou carregar .env no shell."""
import argparse
import getpass
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
API = "src/Workoutly.Api/Workoutly.Api.csproj"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["init", "migrate", "run", "create-teacher"])
    parser.add_argument("--native", action="store_true", help="Usar a instância nativa já iniciada por Executar-local.command")
    arguments = parser.parse_args()
    command = arguments.command
    if command == "init":
        password, root_password = secrets.token_hex(24), secrets.token_hex(24)
        content = (
            "MYSQL_PORT=3317\nMYSQL_DATABASE=workoutly\nMYSQL_USER=workoutly\n"
            f"MYSQL_PASSWORD={password}\nMYSQL_ROOT_PASSWORD={root_password}\n"
            "ConnectionStrings__Workoutly=Server=127.0.0.1;Port=3317;Database=workoutly;"
            f"User ID=workoutly;Password={password};SslMode=Required\n"
        )
        try:
            descriptor = os.open(ROOT / ".env", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            print(".env já existe; nenhuma credencial foi alterada.")
            return 1
        with os.fdopen(descriptor, "w", encoding="utf-8") as file:
            file.write(content)
        print(".env criado com senhas aleatórias. Não versionar nem compartilhar esse arquivo.")
        return 0

    values = {}
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.lstrip().startswith("#"):
                key, value = line.split("=", 1)
                values[key.strip()] = value.strip()
    environment = os.environ.copy()
    environment.setdefault("ASPNETCORE_ENVIRONMENT", "Development")
    connection = values.get("ConnectionStrings__Workoutly") or environment.get("ConnectionStrings__Workoutly")
    if arguments.native:
        runtime = ROOT / ".local/native-mysql/runtime.json"
        if not runtime.exists():
            print("Inicie ou reinicie Executar-local.command antes de usar --native.", file=sys.stderr)
            return 1
        socket = Path(json.loads(runtime.read_text())["socket"])
        if not socket.exists():
            print("A instância nativa não está ativa. Reinicie Executar-local.command.", file=sys.stderr)
            return 1
        quoted_password = '"' + values["MYSQL_PASSWORD"].replace('"', '""') + '"'
        connection = f"Server={socket};Database=workoutly;User ID=workoutly;Password={quoted_password};SslMode=Required"
    if not connection:
        print("Defina ConnectionStrings__Workoutly ou prepare o .env conforme o README.md.", file=sys.stderr)
        return 1
    environment["ConnectionStrings__Workoutly"] = connection
    local_dotnet = Path.home() / ".dotnet" / "dotnet"
    dotnet = environment.get("DOTNET_COMMAND") or (str(local_dotnet) if local_dotnet.is_file() else shutil.which("dotnet"))
    if not dotnet:
        print("SDK .NET não encontrado. Configure DOTNET_COMMAND.", file=sys.stderr)
        return 1
    arguments = ["run", "--project", API, "--no-launch-profile"]
    if command == "create-teacher":
        for key, prompt in (("TeacherSetup__Name", "Nome do professor: "), ("TeacherSetup__Email", "E-mail: ")):
            if not environment.get(key):
                environment[key] = input(prompt)
        if not environment.get("TeacherSetup__Password"):
            password = getpass.getpass("Senha (10 a 128 caracteres): ")
            if password != getpass.getpass("Confirme a senha: "):
                print("As senhas não coincidem.", file=sys.stderr)
                return 1
            environment["TeacherSetup__Password"] = password
        arguments += ["--", "--create-teacher"]
    else:
        arguments += ["--", "--migrate"] if command == "migrate" else ["--urls", "http://localhost:5186"]
    return subprocess.call([dotnet, *arguments], cwd=ROOT, env=environment)


if __name__ == "__main__":
    sys.exit(main())
