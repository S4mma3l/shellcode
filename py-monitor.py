# py-monitor-v3.py
# Herramienta de monitoreo con corrección para el uso de WMI en hilos.

import wmi
import psutil
import threading
import time
from datetime import datetime
import pythoncom # <--- 1. IMPORTACIÓN AÑADIDA

# --- NUEVA SECCIÓN: Snapshot de Procesos Iniciales ---

def listar_procesos_iniciales():
    """
    Obtiene y muestra una lista de todos los procesos que se están ejecutando
    en el momento en que se inicia el script.
    """
    print("--- Snapshot de Procesos Iniciales ---")
    for proc in psutil.process_iter(['pid', 'name', 'ppid']):
        try:
            print(f"EXISTING_PROC  | PID: {proc.info['pid']:<6} | PPID: {proc.info['ppid']:<6} | Name: {proc.info['name']}")
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    print("--- Fin del Snapshot, iniciando monitoreo en tiempo real ---")


# --- Sección de Monitoreo de Procesos Nuevos ---

def monitor_procesos_nuevos():
    """
    Utiliza WMI para suscribirse a eventos de creación de procesos en tiempo real.
    """
    # --- 2. LÍNEA CLAVE AÑADIDA ---
    # Inicializamos la librería COM para este hilo específico.
    # Esto es obligatorio para que WMI funcione correctamente dentro de un hilo.
    pythoncom.CoInitializeEx(0)
    
    print("[+] Iniciando monitor de procesos nuevos...")
    c = wmi.WMI()
    watcher = c.watch_for(
        notification_type="Creation",
        wmi_class="Win32_Process",
        delay_secs=1
    )

    while True:
        try:
            nuevo_proceso = watcher()
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            print(f"PROCESS_CREATE | {timestamp} | PID: {nuevo_proceso.ProcessId:<6} | PPID: {nuevo_proceso.ParentProcessId:<6} | Name: {nuevo_proceso.Name:<25} | Command: {nuevo_proceso.CommandLine}")
        
        except Exception as e:
            # Si el script se detiene, la llamada a watcher() puede fallar.
            # Salimos del bucle de forma limpia en ese caso.
            break


# --- Sección de Monitoreo de Red ---

def monitor_red():
    """
    Comprueba las conexiones de red activas a intervalos regulares y reporta las nuevas.
    """
    print("[+] Iniciando monitor de red...")
    conexiones_vistas = set()
    
    while True:
        try:
            for conn in psutil.net_connections(kind='inet'):
                if conn.status in ['ESTABLISHED', 'CLOSE_WAIT'] and conn.raddr:
                    firma_conn = (conn.laddr, conn.raddr, conn.pid)

                    if firma_conn not in conexiones_vistas:
                        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        
                        try:
                            proceso = psutil.Process(conn.pid)
                            nombre_proceso = proceso.name()
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            nombre_proceso = "N/A"
                        
                        ip_remota = conn.raddr.ip
                        puerto_remoto = conn.raddr.port

                        print(f"NETWORK_CONNECT| {timestamp} | PID: {conn.pid:<6} | Name: {nombre_proceso:<25} | Remote: {ip_remota}:{puerto_remoto}")
                        
                        conexiones_vistas.add(firma_conn)
            
            time.sleep(2)
        
        except Exception as e:
            # Si el script se detiene, salimos del bucle.
            break


# --- Bloque Principal de Ejecución ---

if __name__ == "__main__":
    print("--- Py-Monitor v3.0 ---")
    print("Presiona Ctrl+C para detener el monitoreo.")

    # 1. Ejecutamos la función del snapshot.
    listar_procesos_iniciales()
    
    # 2. Iniciamos los monitores en tiempo real usando hilos.
    hilo_procesos = threading.Thread(target=monitor_procesos_nuevos)
    hilo_procesos.daemon = True
    
    hilo_red = threading.Thread(target=monitor_red)
    hilo_red.daemon = True
    
    hilo_procesos.start()
    hilo_red.start()

    # Mantenemos el script principal vivo.
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[+] Monitoreo detenido por el usuario.")