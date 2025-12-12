import os
from app import create_app

# Set default environment to production if not set
if 'APP_ENV' not in os.environ:
    os.environ['APP_ENV'] = 'production'

application = create_app()

if __name__ == "__main__":
    application.run()
