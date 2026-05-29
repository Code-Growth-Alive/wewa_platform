import hashlib
from uuid import uuid4

from django.core.cache import cache
from django.core import signing

RESET_TOKEN_MAX_AGE = 15 * 60
RESET_TOKEN_SALT = 'wewa-password-reset'


def _token_cache_key(token):
    token_hash = hashlib.sha256(token.encode('utf-8')).hexdigest()
    return f'password_reset_token:{token_hash}'


def create_password_reset_token(user):
    token = signing.TimestampSigner(salt=RESET_TOKEN_SALT).sign(f'{user.id}:{uuid4().hex}')
    cache.set(_token_cache_key(token), user.id, timeout=RESET_TOKEN_MAX_AGE)
    return token


def get_token_user_id(token):
    try:
        value = signing.TimestampSigner(salt=RESET_TOKEN_SALT).unsign(
            token,
            max_age=RESET_TOKEN_MAX_AGE
        )
    except signing.BadSignature:
        return None

    try:
        user_id = int(value.split(':', 1)[0])
    except (TypeError, ValueError, IndexError):
        return None

    cached_user_id = cache.get(_token_cache_key(token))
    if cached_user_id != user_id:
        return None
    return user_id


def invalidate_password_reset_token(token):
    cache.delete(_token_cache_key(token))
