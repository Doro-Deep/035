"""
图像识别与特征提取系统 - 历史记录蓝图
负责历史记录查询、查看和导出功能
"""
import os
import csv
import json
from datetime import datetime, timedelta
from io import StringIO
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app, Response, send_file
from flask_login import login_required, current_user
from app.models import RecognitionHistory, db
from app.utils import permission_required

# 创建历史记录蓝图
history_bp = Blueprint('history', __name__)


@history_bp.route('/')
@login_required
def list():
    """
    历史记录列表页面
    支持分页、搜索和筛选
    """
    # 获取查询参数
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    operation_type = request.args.get('operation_type', '')
    search = request.args.get('search', '')
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    
    # 构建查询
    query = RecognitionHistory.query
    
    # 普通用户只能查看自己的记录
    if not current_user.has_role('admin'):
        query = query.filter_by(user_id=current_user.id)
    
    # 按操作类型筛选
    if operation_type:
        query = query.filter_by(operation_type=operation_type)
    
    # 按搜索关键词筛选（原始文件名）
    if search:
        query = query.filter(RecognitionHistory.original_filename.contains(search))
    
    # 按日期筛选
    if date_from:
        try:
            from_date = datetime.strptime(date_from, '%Y-%m-%d')
            query = query.filter(RecognitionHistory.created_at >= from_date)
        except:
            pass
    
    if date_to:
        try:
            to_date = datetime.strptime(date_to, '%Y-%m-%d') + timedelta(days=1)
            query = query.filter(RecognitionHistory.created_at < to_date)
        except:
            pass
    
    # 按创建时间降序排列
    query = query.order_by(RecognitionHistory.created_at.desc())
    
    # 分页
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    histories = pagination.items
    
    # 获取所有操作类型（用于筛选下拉框）
    if current_user.has_role('admin'):
        operation_types = db.session.query(RecognitionHistory.operation_type).distinct().all()
    else:
        operation_types = db.session.query(RecognitionHistory.operation_type).filter_by(
            user_id=current_user.id
        ).distinct().all()
    
    operation_types = [ot[0] for ot in operation_types]
    
    # 操作类型名称映射
    operation_names = {
        'detect': '物体识别',
        'face_detect': '人脸检测',
        'feature_extract': '特征提取',
        'compare': '相似度对比',
        'preprocess_resize': '图像缩放',
        'preprocess_crop': '图像裁剪',
        'preprocess_grayscale': '灰度转换',
        'preprocess_rotate': '图像旋转',
        'preprocess_brightness': '亮度对比度调整',
        'preprocess_blur': '图像模糊',
        'batch_detect': '批量物体识别',
        'batch_face_detect': '批量人脸检测',
        'batch_feature_extract': '批量特征提取'
    }
    
    return render_template(
        'history/list.html',
        histories=histories,
        pagination=pagination,
        operation_types=operation_types,
        operation_names=operation_names,
        current_filters={
            'operation_type': operation_type,
            'search': search,
            'date_from': date_from,
            'date_to': date_to,
            'per_page': per_page
        }
    )


@history_bp.route('/view/<int:history_id>')
@login_required
def view(history_id):
    """
    查看单条历史记录详情
    
    Args:
        history_id: 历史记录ID
    """
    history = RecognitionHistory.query.get_or_404(history_id)
    
    # 检查权限
    if not current_user.has_role('admin') and history.user_id != current_user.id:
        flash('您没有权限查看此记录。', 'danger')
        return redirect(url_for('history.list'))
    
    # 解析识别结果
    try:
        recognition_result = json.loads(history.recognition_result) if history.recognition_result else {}
    except json.JSONDecodeError:
        recognition_result = {'error': '无法解析识别结果'}
    
    # 操作类型名称
    operation_names = {
        'detect': '物体识别',
        'face_detect': '人脸检测',
        'feature_extract': '特征提取',
        'compare': '相似度对比',
        'preprocess_resize': '图像缩放',
        'preprocess_crop': '图像裁剪',
        'preprocess_grayscale': '灰度转换',
        'preprocess_rotate': '图像旋转',
        'preprocess_brightness': '亮度对比度调整',
        'preprocess_blur': '图像模糊',
        'batch_detect': '批量物体识别',
        'batch_face_detect': '批量人脸检测',
        'batch_feature_extract': '批量特征提取'
    }
    
    return render_template(
        'history/view.html',
        history=history,
        recognition_result=recognition_result,
        operation_name=operation_names.get(history.operation_type, history.operation_type)
    )


@history_bp.route('/delete/<int:history_id>', methods=['POST'])
@login_required
def delete(history_id):
    """
    删除历史记录
    
    Args:
        history_id: 历史记录ID
    """
    history = RecognitionHistory.query.get_or_404(history_id)
    
    # 检查权限
    if not current_user.has_role('admin') and history.user_id != current_user.id:
        flash('您没有权限删除此记录。', 'danger')
        return redirect(url_for('history.list'))
    
    # 删除相关文件（可选）
    try:
        if history.file_path and os.path.exists(history.file_path):
            os.remove(history.file_path)
        if history.result_image_path and os.path.exists(history.result_image_path):
            os.remove(history.result_image_path)
    except:
        pass  # 忽略文件删除错误
    
    # 删除数据库记录
    db.session.delete(history)
    db.session.commit()
    
    flash('记录已成功删除。', 'success')
    return redirect(url_for('history.list'))


@history_bp.route('/delete_selected', methods=['POST'])
@login_required
def delete_selected():
    """
    批量删除历史记录
    """
    selected_ids = request.form.getlist('selected')
    
    if not selected_ids:
        flash('请先选择要删除的记录。', 'warning')
        return redirect(url_for('history.list'))
    
    deleted_count = 0
    
    for history_id in selected_ids:
        try:
            history = RecognitionHistory.query.get(int(history_id))
            if history:
                # 检查权限
                if current_user.has_role('admin') or history.user_id == current_user.id:
                    # 删除文件
                    try:
                        if history.file_path and os.path.exists(history.file_path):
                            os.remove(history.file_path)
                        if history.result_image_path and os.path.exists(history.result_image_path):
                            os.remove(history.result_image_path)
                    except:
                        pass
                    
                    db.session.delete(history)
                    deleted_count += 1
        except:
            continue
    
    db.session.commit()
    
    flash(f'已成功删除 {deleted_count} 条记录。', 'success')
    return redirect(url_for('history.list'))


@history_bp.route('/export/csv')
@login_required
def export_csv():
    """
    导出历史记录为CSV格式
    """
    # 获取筛选条件
    operation_type = request.args.get('operation_type', '')
    search = request.args.get('search', '')
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    
    # 构建查询
    query = RecognitionHistory.query
    
    if not current_user.has_role('admin'):
        query = query.filter_by(user_id=current_user.id)
    
    if operation_type:
        query = query.filter_by(operation_type=operation_type)
    
    if search:
        query = query.filter(RecognitionHistory.original_filename.contains(search))
    
    if date_from:
        try:
            from_date = datetime.strptime(date_from, '%Y-%m-%d')
            query = query.filter(RecognitionHistory.created_at >= from_date)
        except:
            pass
    
    if date_to:
        try:
            to_date = datetime.strptime(date_to, '%Y-%m-%d') + timedelta(days=1)
            query = query.filter(RecognitionHistory.created_at < to_date)
        except:
            pass
    
    histories = query.order_by(RecognitionHistory.created_at.desc()).all()
    
    # 操作类型名称映射
    operation_names = {
        'detect': '物体识别',
        'face_detect': '人脸检测',
        'feature_extract': '特征提取',
        'compare': '相似度对比',
        'preprocess_resize': '图像缩放',
        'preprocess_crop': '图像裁剪',
        'preprocess_grayscale': '灰度转换',
        'preprocess_rotate': '图像旋转',
        'preprocess_brightness': '亮度对比度调整',
        'preprocess_blur': '图像模糊',
        'batch_detect': '批量物体识别',
        'batch_face_detect': '批量人脸检测',
        'batch_feature_extract': '批量特征提取'
    }
    
    # 创建CSV内容
    output = StringIO()
    writer = csv.writer(output)
    
    # 写入表头
    writer.writerow([
        'ID',
        '原始文件名',
        '操作类型',
        '置信度',
        '文件大小(字节)',
        '文件类型',
        '创建时间',
        '结果图像路径'
    ])
    
    # 写入数据
    for history in histories:
        writer.writerow([
            history.id,
            history.original_filename,
            operation_names.get(history.operation_type, history.operation_type),
            history.confidence if history.confidence else '',
            history.file_size if history.file_size else '',
            history.file_type if history.file_type else '',
            history.created_at.strftime('%Y-%m-%d %H:%M:%S') if history.created_at else '',
            history.result_image_path if history.result_image_path else ''
        ])
    
    # 准备响应
    output.seek(0)
    filename = f'image_recognition_history_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
    
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={
            'Content-Disposition': f'attachment; filename="{filename}"',
            'Content-Type': 'text/csv; charset=utf-8-sig'
        }
    )


@history_bp.route('/export/json')
@login_required
def export_json():
    """
    导出历史记录为JSON格式
    """
    # 获取筛选条件
    operation_type = request.args.get('operation_type', '')
    search = request.args.get('search', '')
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    
    # 构建查询
    query = RecognitionHistory.query
    
    if not current_user.has_role('admin'):
        query = query.filter_by(user_id=current_user.id)
    
    if operation_type:
        query = query.filter_by(operation_type=operation_type)
    
    if search:
        query = query.filter(RecognitionHistory.original_filename.contains(search))
    
    if date_from:
        try:
            from_date = datetime.strptime(date_from, '%Y-%m-%d')
            query = query.filter(RecognitionHistory.created_at >= from_date)
        except:
            pass
    
    if date_to:
        try:
            to_date = datetime.strptime(date_to, '%Y-%m-%d') + timedelta(days=1)
            query = query.filter(RecognitionHistory.created_at < to_date)
        except:
            pass
    
    histories = query.order_by(RecognitionHistory.created_at.desc()).all()
    
    # 转换为JSON格式
    result = {
        'export_time': datetime.now().isoformat(),
        'total_records': len(histories),
        'records': []
    }
    
    for history in histories:
        try:
            recognition_data = json.loads(history.recognition_result) if history.recognition_result else {}
        except:
            recognition_data = {}
        
        result['records'].append({
            'id': history.id,
            'user_id': history.user_id,
            'original_filename': history.original_filename,
            'saved_filename': history.saved_filename,
            'file_path': history.file_path,
            'file_size': history.file_size,
            'file_type': history.file_type,
            'operation_type': history.operation_type,
            'recognition_result': recognition_data,
            'confidence': history.confidence,
            'result_image_path': history.result_image_path,
            'created_at': history.created_at.isoformat() if history.created_at else None
        })
    
    # 准备响应
    filename = f'image_recognition_history_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
    
    return Response(
        json.dumps(result, ensure_ascii=False, indent=2),
        mimetype='application/json',
        headers={
            'Content-Disposition': f'attachment; filename="{filename}"'
        }
    )


@history_bp.route('/stats')
@login_required
def stats():
    """
    历史记录统计页面
    """
    # 基础统计
    if current_user.has_role('admin'):
        total_count = RecognitionHistory.query.count()
    else:
        total_count = RecognitionHistory.query.filter_by(user_id=current_user.id).count()
    
    # 按操作类型统计
    query = db.session.query(
        RecognitionHistory.operation_type,
        db.func.count(RecognitionHistory.id).label('count')
    )
    
    if not current_user.has_role('admin'):
        query = query.filter_by(user_id=current_user.id)
    
    operation_stats = query.group_by(RecognitionHistory.operation_type).all()
    
    # 操作类型名称映射
    operation_names = {
        'detect': '物体识别',
        'face_detect': '人脸检测',
        'feature_extract': '特征提取',
        'compare': '相似度对比',
        'preprocess_resize': '图像缩放',
        'preprocess_crop': '图像裁剪',
        'preprocess_grayscale': '灰度转换',
        'preprocess_rotate': '图像旋转',
        'preprocess_brightness': '亮度对比度调整',
        'preprocess_blur': '图像模糊',
        'batch_detect': '批量物体识别',
        'batch_face_detect': '批量人脸检测',
        'batch_feature_extract': '批量特征提取'
    }
    
    # 格式化统计数据
    stats_data = []
    for op_type, count in operation_stats:
        stats_data.append({
            'type': op_type,
            'name': operation_names.get(op_type, op_type),
            'count': count,
            'percentage': round(count / total_count * 100, 2) if total_count > 0 else 0
        })
    
    # 按日期统计（最近30天）
    from sqlalchemy import func
    
    date_query = db.session.query(
        func.date(RecognitionHistory.created_at).label('date'),
        func.count(RecognitionHistory.id).label('count')
    )
    
    if not current_user.has_role('admin'):
        date_query = date_query.filter_by(user_id=current_user.id)
    
    thirty_days_ago = datetime.now() - timedelta(days=30)
    date_query = date_query.filter(RecognitionHistory.created_at >= thirty_days_ago)
    date_query = date_query.group_by(func.date(RecognitionHistory.created_at))
    date_query = date_query.order_by('date')
    
    date_stats = date_query.all()
    
    return render_template(
        'history/stats.html',
        total_count=total_count,
        operation_stats=stats_data,
        date_stats=[(str(d), c) for d, c in date_stats]
    )
