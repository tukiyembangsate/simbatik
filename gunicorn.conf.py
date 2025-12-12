import multiprocessing
import os

# Server Socket
bind = "0.0.0.0:8000"
backlog = 2048

# Worker Processes
# Rule of thumb: 2-4 x $(NUM_CORES)
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "sync"
worker_connections = 1000
timeout = 30
keepalive = 2

# Process Naming
proc_name = "simbatik"

# Logging
errorlog = "-"
loglevel = "info"
accesslog = "-"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s"'

# Environment
raw_env = [
    "APP_ENV=production"
]

def on_starting(server):
    print("Starting Simbatik Application Server...")
