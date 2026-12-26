# -*- coding: utf-8 -*-
"""数据大屏统计接口。"""
from flask import Blueprint

from ..responses import ok
from ..services import stats as stats_service

bp = Blueprint("stats", __name__)


@bp.route("/stats/dashboard", methods=["GET"])
def dashboard():
    """数据大屏聚合指标：总量、今日、趋势、等级分布、病害排行。"""
    return ok(stats_service.dashboard())
