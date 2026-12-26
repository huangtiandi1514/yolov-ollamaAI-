# -*- coding: utf-8 -*-
"""收藏方案接口。"""
from flask import Blueprint, request

from ..responses import ok, fail
from ..services import get_store

bp = Blueprint("favorites", __name__)


@bp.route("/favorites", methods=["GET"])
def favorites():
    return ok(get_store()["favorites"].list_favorites())


@bp.route("/favorites/add", methods=["POST"])
def add_favorite():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    content = (data.get("content") or "").strip()
    if not title or not content:
        return fail("标题和内容不能为空", 400, 400)
    if len(content) > 20000:
        return fail("内容过长", 400, 400)
    get_store()["favorites"].add_favorite(title, content)
    return ok(msg="收藏成功")


@bp.route("/favorites/delete", methods=["POST"])
def delete_favorite():
    data = request.get_json(silent=True) or {}
    try:
        index = int(data.get("index", -1))
    except (TypeError, ValueError):
        index = -1
    ok_flag = get_store()["favorites"].delete_favorite(index)
    if not ok_flag:
        return fail("删除失败：收藏不存在", 404, 404)
    return ok(msg="删除成功")
