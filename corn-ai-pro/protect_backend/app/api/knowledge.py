# -*- coding: utf-8 -*-
"""病害知识库接口。"""
from flask import Blueprint, request

from ..errors import ApiError
from ..responses import ok, fail
from ..services import knowledge as kb

bp = Blueprint("knowledge", __name__)


@bp.route("/knowledge", methods=["GET"])
def knowledge_list():
    category = (request.args.get("category") or "").strip()
    keyword = (request.args.get("keyword") or "").strip()
    items = kb.list_all(category, keyword)
    return ok({"count": len(items), "categories": kb.categories(), "list": items})


@bp.route("/knowledge/<int:kid>", methods=["GET"])
def knowledge_detail(kid):
    try:
        return ok(kb.get_detail(kid))
    except ApiError as exc:
        return fail(exc.message, exc.code, exc.http_status)
