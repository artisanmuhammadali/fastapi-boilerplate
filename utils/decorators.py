from functools import wraps
from inspect import iscoroutinefunction
from fastapi import HTTPException
import traceback
from core.logger import logger


def handle_exceptions(func):
    if iscoroutinefunction(func):

        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            try:
                return await func(*args, **kwargs)
            except HTTPException:
                raise
            except Exception as e:
                logger.error(f"Error occurred in {func.__name__}: {e}")
                traceback.print_exc()
                raise HTTPException(
                    status_code=500,
                    detail=str(e)
                )

        return async_wrapper

    @wraps(func)
    def sync_wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error occurred in {func.__name__}: {e}")
            traceback.print_exc()
            raise HTTPException(
                status_code=500,
                detail=str(e)
            )

    return sync_wrapper