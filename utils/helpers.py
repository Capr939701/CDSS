import time
import functools
from flask import jsonify
from utils.logger import logger

def time_function(f):
    """Decorator to measure and log the execution time of a function."""
    @functools.wraps(f)
    def wrapper(*args, **kwargs):
        start_time = time.perf_counter()
        result = f(*args, **kwargs)
        end_time = time.perf_counter()
        duration = (end_time - start_time) * 1000 # Convert to ms
        logger.info(f"Performance: {f.__name__} took {duration:.2f}ms")
        return result
    return wrapper

def success_response(data=None, status_code=200):
    """Returns a standardized success JSON response."""
    response = {
        "status": "success",
        "data": data
    }
    return jsonify(response), status_code

def error_response(message="An error occurred", status_code=400):
    """Returns a standardized error JSON response."""
    response = {
        "status": "error",
        "message": message
    }
    return jsonify(response), status_code
