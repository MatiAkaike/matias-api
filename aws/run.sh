#!/bin/sh
# Punto de entrada de la Lambda: Lambda Web Adapter (/opt/bootstrap) ejecuta este
# script y reenvía cada solicitud HTTP a uvicorn en 127.0.0.1:8080.
exec python3 /var/task/aws/arranque.py
