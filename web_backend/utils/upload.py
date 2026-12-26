import os
import uuid

from werkzeug.utils import secure_filename

from config import Config

ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'webp'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_upload(file, subdir='images'):
    """保存上传文件，返回 (url, error)"""
    if not file or not file.filename:
        return None, '请选择要上传的文件'
    if not allowed_file(file.filename):
        return None, '仅支持 jpg/jpeg/png/webp 格式'
    ext = file.filename.rsplit('.', 1)[1].lower()
    target_dir = os.path.join(Config.UPLOAD_FOLDER, subdir)
    os.makedirs(target_dir, exist_ok=True)
    filename = f'{uuid.uuid4().hex}.{ext}'
    file.save(os.path.join(target_dir, filename))
    return f'/uploads/{subdir}/{filename}', None
