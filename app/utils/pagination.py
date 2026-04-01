from fastapi import Query


class PaginationParams:
    """
    Reusable FastAPI dependency for pagination.

    Usage:
        @router.get("/items")
        async def list_items(pagination: Annotated[PaginationParams, Depends()]):
            skip = pagination.skip
            limit = pagination.limit
    """

    def __init__(
        self,
        page: int = Query(default=1, ge=1, description="Page number (1-indexed)"),
        page_size: int = Query(default=20, ge=1, le=100, description="Items per page"),
    ):
        self.page = page
        self.page_size = page_size

    @property
    def skip(self) -> int:
        return (self.page - 1) * self.page_size

    @property
    def limit(self) -> int:
        return self.page_size
