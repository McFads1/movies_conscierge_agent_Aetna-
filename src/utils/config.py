import os
from dotenv import dotenv_values

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ENV = dotenv_values(os.path.join(BASE_DIR, '.env'))


DB_DIR = os.path.join(BASE_DIR, 'db')
MOVIES_DB_PATH = os.path.join(DB_DIR, 'movies.db')
RATINGS_DB_PATH = os.path.join(DB_DIR, 'ratings.db')

OPENAI_API_KEY = ENV.get("OPENAI_API_KEY")

