import psycopg
from redis import Redis


def database():
    return psycopg.connect("postgresql://lab:local-only@postgres/lab")


def cache():
    return Redis(host="redis", decode_responses=True)
