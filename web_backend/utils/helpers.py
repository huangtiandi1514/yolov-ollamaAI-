def paginate(query, page=1, page_size=10):
    """分页工具，返回 (items, total, page, page_size, has_more)"""
    try:
        page = max(int(page), 1)
    except (TypeError, ValueError):
        page = 1
    try:
        page_size = min(max(int(page_size), 1), 50)
    except (TypeError, ValueError):
        page_size = 10
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    has_more = page * page_size < total
    return items, total, page, page_size, has_more


def page_result(items, total, page, page_size, has_more):
    return {
        'list': items,
        'total': total,
        'page': page,
        'page_size': page_size,
        'has_more': has_more,
    }
