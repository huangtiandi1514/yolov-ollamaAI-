from flask import Blueprint, request

from extensions import db
from utils.decorators import login_required
from utils.response import fail, success
from utils.upload import save_upload

upload_bp = Blueprint('upload', __name__, url_prefix='/api/upload')


@upload_bp.route('/image', methods=['POST'])
@login_required
def upload_image(_user):
    file = request.files.get('file')
    if not file:
        return fail('请选择要上传的图片', 400)
    url, err = save_upload(file, subdir='images')
    if err:
        return fail(err, 400)
    return success({'url': url}, '上传成功', 200)


@upload_bp.route('/avatar', methods=['POST'])
@login_required
def upload_avatar(user):
    file = request.files.get('file')
    if not file:
        return fail('请选择要上传的图片', 400)
    url, err = save_upload(file, subdir='avatars')
    if err:
        return fail(err, 400)
    user.avatar = url
    db.session.commit()
    return success({'url': url, 'avatar': url}, '头像更新成功', 200)
