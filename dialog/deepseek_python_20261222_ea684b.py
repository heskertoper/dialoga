from aiogram import Router

from . import utility, fun, auto, moderation, admin


def setup_routers() -> Router:
    main = Router()
    main.include_router(admin.router)
    main.include_router(moderation.router)
    main.include_router(auto.router)
    main.include_router(fun.router)
    main.include_router(utility.router)
    return main