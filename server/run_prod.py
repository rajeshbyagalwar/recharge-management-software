from waitress import serve
from app import app
import logging

if __name__ == '__main__':
    # Configure logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger('waitress')
    logger.info("Starting production server on http://localhost:5000")
    
    # Serve the app using Waitress
    serve(app, host='0.0.0.0', port=5000, threads=8)
