from fastapi import Request, HTTPException

def auth_user(request: Request):

    user = request.state.user 
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Not authenticated"
        )

    return user