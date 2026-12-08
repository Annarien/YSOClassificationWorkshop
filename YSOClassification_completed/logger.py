import os
import logging
from datetime import datetime

def get_unique_log_filename(base_dir='logs', base_name='log'):
    if not os.path.exists(base_dir):
        os.makedirs(base_dir)
    
    date_str = datetime.now().strftime('%Y-%m-%d')
    counter = 1
    while True:
        log_filename = f"{base_dir}/{base_name}_{date_str}_{counter}.log"
        if not os.path.exists(log_filename):
            return log_filename
        counter += 1

def InitializeLogger(log_level=logging.INFO):
    log_filename = get_unique_log_filename()
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s | %(levelname)s | %(message)s',
        handlers=[
            logging.FileHandler(log_filename),
            logging.StreamHandler()
        ]
    )

def LogInfo(message):
    logging.info(message)
