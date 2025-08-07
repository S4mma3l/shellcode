# target.py
import time
import os

# Mostramos nuestro propio PID para que sea fácil de encontrar.
print(f"[*] Proceso objetivo iniciado. Mi PID es: {os.getpid()}")
print("[*] Esperando inyección... Presiona Ctrl+C para salir.")

try:
    while True:
        time.sleep(10)
except KeyboardInterrupt:
    print("\n[*] Proceso objetivo detenido.")