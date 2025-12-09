from collections import OrderedDict
from rest_framework.pagination import PageNumberPagination, BasePagination
from rest_framework.response import Response


class CustomPageNumberPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100


class MessageKeysetPagination(BasePagination):
    """
    ID-based keyset pagination for chat messages.

    This is more efficient and simpler than cursor-based pagination:
    - Uses message ID directly (human-readable)
    - No base64 encoding
    - Smaller query parameters
    - Easy to implement in frontend

    Query parameters:
    - after_id: Get messages with ID less than this (newer to older)
    - before_id: Get messages with ID greater than this (older to newer)
    - page_size: Number of items per page (default: 50, max: 100)

    Example:
    GET /messages/                    # First page (newest messages)
    GET /messages/?after_id=100       # Messages older than ID 100
    GET /messages/?before_id=50       # Messages newer than ID 50
    GET /messages/?page_size=20       # Custom page size

    Response format:
    {
        "next_id": 50,        # Use this as after_id for next page
        "previous_id": 100,   # Use this as before_id for previous page
        "has_more": true,     # Are there more messages?
        "page_size": 50,
        "results": [...]
    }
    """
    page_size = 50
    max_page_size = 100
    page_size_query_param = 'page_size'
    after_id_param = 'after_id'
    before_id_param = 'before_id'

    def paginate_queryset(self, queryset, request, view=None):
        """
        Paginate the queryset using ID-based keyset pagination.
        """
        self.request = request

        # Get page size from query params
        page_size = self.get_page_size(request)
        if page_size is None:
            return None

        # Get pagination parameters
        after_id = request.query_params.get(self.after_id_param)
        before_id = request.query_params.get(self.before_id_param)

        # Apply filters based on pagination direction
        if after_id:
            # Get messages older than after_id (descending order)
            queryset = queryset.filter(id__lt=after_id)
        elif before_id:
            # Get messages newer than before_id (need to reverse)
            queryset = queryset.filter(id__gt=before_id).order_by('created_at', 'id')

        # Fetch one extra to check if there are more results
        self.page_size = page_size
        results = list(queryset[:page_size + 1])

        # Check if there are more results
        self.has_more = len(results) > page_size
        if self.has_more:
            results = results[:page_size]

        # If we used before_id, reverse the results back to descending order
        if before_id:
            results = list(reversed(results))

        self.results = results
        return results

    def get_paginated_response(self, data):
        """
        Return paginated response with next/previous IDs.
        """
        next_id = None
        previous_id = None

        if self.results:
            # next_id is the ID of the last message (for going to older messages)
            next_id = self.results[-1].id if self.has_more else None
            # previous_id is the ID of the first message (for going to newer messages)
            previous_id = self.results[0].id

        return Response(OrderedDict([
            ('next_id', next_id),
            ('previous_id', previous_id),
            ('has_more', self.has_more),
            ('page_size', self.page_size),
            ('results', data)
        ]))

    def get_page_size(self, request):
        """
        Get page size from query params with validation.
        """
        try:
            page_size = int(request.query_params.get(
                self.page_size_query_param,
                self.page_size
            ))
            if page_size > self.max_page_size:
                page_size = self.max_page_size
            elif page_size < 1:
                page_size = self.page_size
            return page_size
        except (ValueError, TypeError):
            return self.page_size