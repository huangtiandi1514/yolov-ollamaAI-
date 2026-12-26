# -*- coding: utf-8 -*-
"""检测记录接口。"""
from flask import Blueprint, request

from ..responses import ok, fail
from ..services import get_store

bp = Blueprint("records", __name__)


@bp.route("/records", methods=["GET"])
def records():
    store = get_store()
    return ok(store["records"].list_records())


@bp.route("/records/delete", methods=["POST"])
def delete_record():
    data = request.get_json(silent=True) or {}
    item = data.get("record")
    if isinstance(item, dict):
        deleted = get_store()["records"].delete_record_item(item)
        if not deleted:
            return fail("删除失败：记录已更新或不存在，请刷新后重试", 409, 409)
        return ok(msg="删除成功")

    # 兼容已安装的旧版前端。
    index = data.get("index")
    if isinstance(index, bool) or not isinstance(index, int) or index < 0:
        return fail("记录序号无效", 400, 400)
    deleted = get_store()["records"].delete_record(index)
    if not deleted:
        return fail("删除失败：检测记录不存在", 404, 404)
    return ok(msg="删除成功")
