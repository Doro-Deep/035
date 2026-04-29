"""
图像识别与特征提取系统 - 图像处理蓝图
负责图像上传、识别、预处理、标注等功能
"""
import os
import json
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app, send_from_directory
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app.models import RecognitionHistory, db
from app.utils import save_uploaded_file, allowed_file, get_result_path, permission_required
from app.services import (
    detect_objects, detect_faces, compare_faces,
    extract_image_features, compare_image_similarity,
    preprocess_image, annotate_image
)

# 创建图像蓝图
image_bp = Blueprint('image', __name__)


@image_bp.route('/upload', methods=['GET', 'POST'])
@login_required
@permission_required('upload')
def upload():
    """
    图像上传页面
    
    GET: 显示上传表单
    POST: 处理图像上传
    """
    if request.method == 'POST':
        # 检查是否有文件上传
        if 'image' not in request.files:
            flash('请选择要上传的文件。', 'danger')
            return redirect(request.url)
        
        file = request.files['image']
        
        if file.filename == '':
            flash('请选择要上传的文件。', 'danger')
            return redirect(request.url)
        
        if file and allowed_file(file.filename):
            # 保存上传的文件
            file_info = save_uploaded_file(file)
            
            if file_info:
                flash(f'文件上传成功！', 'success')
                return redirect(url_for('image.process', filename=file_info['saved_filename']))
            else:
                flash('文件保存失败，请重试。', 'danger')
                return redirect(request.url)
        else:
            flash('不支持的文件格式，请上传JPG、PNG、GIF等图片文件。', 'danger')
            return redirect(request.url)
    
    # GET请求，显示上传页面
    return render_template('image/upload.html')


@image_bp.route('/process/<filename>', methods=['GET', 'POST'])
@login_required
def process(filename):
    """
    图像处理页面
    
    GET: 显示图像处理选项
    POST: 执行选定的处理操作
    """
    upload_folder = current_app.config['UPLOAD_FOLDER']
    image_path = os.path.join(upload_folder, filename)
    
    # 检查文件是否存在
    if not os.path.exists(image_path):
        flash('图像文件不存在。', 'danger')
        return redirect(url_for('image.upload'))
    
    if request.method == 'POST':
        # 获取操作类型
        operation = request.form.get('operation', 'detect')
        
        # 执行相应的处理
        result = None
        operation_type = operation
        result_image_path = None
        
        try:
            if operation == 'detect':
                # 物体识别
                confidence_threshold = float(request.form.get('confidence_threshold', 0.5))
                result = detect_objects(image_path, confidence_threshold)
                
                # 标注结果
                if result.get('success') and result.get('objects'):
                    result_image_path = get_result_path(filename, 'detect')
                    annotate_image(
                        image_path, result_image_path,
                        'detection_result',
                        detection_result=result,
                        operation_type='detect'
                    )
                
            elif operation == 'face_detect':
                # 人脸检测
                method = request.form.get('method', 'haar')
                result = detect_faces(image_path, method)
                
                # 标注结果
                if result.get('success') and result.get('faces'):
                    result_image_path = get_result_path(filename, 'face_detect')
                    annotate_image(
                        image_path, result_image_path,
                        'detection_result',
                        detection_result=result,
                        operation_type='face_detect'
                    )
                
            elif operation == 'feature_extract':
                # 特征提取
                result = extract_image_features(image_path)
                
                # 标注结果（添加文本信息）
                if result.get('success'):
                    result_image_path = get_result_path(filename, 'feature_extract')
                    annotate_image(
                        image_path, result_image_path,
                        'detection_result',
                        detection_result=result,
                        operation_type='feature_extract'
                    )
                
            elif operation == 'preprocess':
                # 图像预处理
                preprocess_type = request.form.get('preprocess_type', 'resize')
                result_image_path = get_result_path(filename, f'preprocess_{preprocess_type}')
                
                if preprocess_type == 'resize':
                    width = int(request.form.get('resize_width', 800))
                    height = request.form.get('resize_height')
                    height = int(height) if height else None
                    keep_ratio = request.form.get('keep_aspect_ratio', 'true') == 'true'
                    
                    result = preprocess_image(
                        image_path, 'resize',
                        output_path=result_image_path,
                        width=width,
                        height=height,
                        keep_aspect_ratio=keep_ratio
                    )
                    
                elif preprocess_type == 'crop':
                    x = int(request.form.get('crop_x', 0))
                    y = int(request.form.get('crop_y', 0))
                    width = int(request.form.get('crop_width', 200))
                    height = int(request.form.get('crop_height', 200))
                    
                    result = preprocess_image(
                        image_path, 'crop',
                        output_path=result_image_path,
                        x=x, y=y, width=width, height=height
                    )
                    
                elif preprocess_type == 'grayscale':
                    result = preprocess_image(
                        image_path, 'grayscale',
                        output_path=result_image_path
                    )
                    
                elif preprocess_type == 'rotate':
                    angle = int(request.form.get('rotate_angle', 90))
                    result = preprocess_image(
                        image_path, 'rotate',
                        output_path=result_image_path,
                        angle=angle
                    )
                    
                elif preprocess_type == 'brightness':
                    brightness = int(request.form.get('brightness_value', 0))
                    contrast = int(request.form.get('contrast_value', 0))
                    result = preprocess_image(
                        image_path, 'brightness_contrast',
                        output_path=result_image_path,
                        brightness=brightness,
                        contrast=contrast
                    )
                    
                elif preprocess_type == 'blur':
                    kernel_size = int(request.form.get('blur_kernel', 5))
                    blur_type = request.form.get('blur_type', 'gaussian')
                    result = preprocess_image(
                        image_path, 'blur',
                        output_path=result_image_path,
                        kernel_size=kernel_size,
                        blur_type=blur_type
                    )
                
                operation_type = f'preprocess_{preprocess_type}'
                
            else:
                flash(f'不支持的操作类型: {operation}', 'danger')
                return redirect(request.url)
            
            # 保存到历史记录
            if result:
                history = RecognitionHistory(
                    user_id=current_user.id,
                    original_filename=filename,
                    saved_filename=filename,
                    file_path=image_path,
                    operation_type=operation_type,
                    recognition_result=json.dumps(result, ensure_ascii=False),
                    result_image_path=result_image_path
                )
                db.session.add(history)
                db.session.commit()
                
                # 显示结果
                return render_template(
                    'image/result.html',
                    filename=filename,
                    operation=operation,
                    operation_type=operation_type,
                    result=result,
                    result_image_path=result_image_path,
                    history_id=history.id
                )
            else:
                flash('处理失败，请重试。', 'danger')
                return redirect(request.url)
                
        except Exception as e:
            flash(f'处理过程中出错: {str(e)}', 'danger')
            return redirect(request.url)
    
    # GET请求，显示处理选项
    return render_template('image/process.html', filename=filename)


@image_bp.route('/compare', methods=['GET', 'POST'])
@login_required
@permission_required('compare')
def compare():
    """
    图像相似度对比页面
    
    GET: 显示对比表单
    POST: 执行对比操作
    """
    if request.method == 'POST':
        # 检查是否有文件上传
        if 'image1' not in request.files or 'image2' not in request.files:
            flash('请选择两张要对比的图像。', 'danger')
            return redirect(request.url)
        
        file1 = request.files['image1']
        file2 = request.files['image2']
        
        if file1.filename == '' or file2.filename == '':
            flash('请选择两张要对比的图像。', 'danger')
            return redirect(request.url)
        
        if not (allowed_file(file1.filename) and allowed_file(file2.filename)):
            flash('不支持的文件格式。', 'danger')
            return redirect(request.url)
        
        # 保存上传的文件
        file_info1 = save_uploaded_file(file1, 'compare')
        file_info2 = save_uploaded_file(file2, 'compare')
        
        if not file_info1 or not file_info2:
            flash('文件保存失败。', 'danger')
            return redirect(request.url)
        
        # 执行相似度对比
        method = request.form.get('method', 'cosine')
        result = compare_image_similarity(
            file_info1['file_path'],
            file_info2['file_path'],
            method=method
        )
        
        # 生成对比结果图像
        result_image_path = None
        if result.get('success'):
            result_image_path = get_result_path('comparison', 'compare')
            annotate_image(
                file_info1['file_path'], result_image_path,
                'comparison',
                image_path2=file_info2['file_path'],
                similarity=result.get('similarity', 0),
                is_similar=result.get('is_similar', False),
                threshold=result.get('threshold', 0.7)
            )
        
        # 保存到历史记录
        history_data = {
            'image1': file_info1,
            'image2': file_info2,
            'comparison_result': result
        }
        
        history = RecognitionHistory(
            user_id=current_user.id,
            original_filename=f"{file_info1['original_filename']} vs {file_info2['original_filename']}",
            saved_filename=f"{file_info1['saved_filename']}_vs_{file_info2['saved_filename']}",
            file_path=file_info1['file_path'],
            operation_type='compare',
            recognition_result=json.dumps(history_data, ensure_ascii=False),
            result_image_path=result_image_path
        )
        db.session.add(history)
        db.session.commit()
        
        return render_template(
            'image/compare_result.html',
            file_info1=file_info1,
            file_info2=file_info2,
            result=result,
            result_image_path=result_image_path,
            history_id=history.id
        )
    
    # GET请求，显示对比表单
    return render_template('image/compare.html')


@image_bp.route('/batch', methods=['GET', 'POST'])
@login_required
@permission_required('batch')
def batch():
    """
    批量识别页面
    
    GET: 显示批量上传表单
    POST: 执行批量识别
    """
    if request.method == 'POST':
        # 检查是否有文件上传
        if 'images' not in request.files:
            flash('请选择要批量处理的图像。', 'danger')
            return redirect(request.url)
        
        files = request.files.getlist('images')
        operation = request.form.get('operation', 'detect')
        
        if not files or all(f.filename == '' for f in files):
            flash('请选择要批量处理的图像。', 'danger')
            return redirect(request.url)
        
        # 检查文件数量限制
        max_images = current_app.config.get('BATCH_MAX_IMAGES', 20)
        valid_files = [f for f in files if f.filename and allowed_file(f.filename)]
        
        if len(valid_files) > max_images:
            flash(f'批量处理最多支持{max_images}张图像，您选择了{len(valid_files)}张。', 'danger')
            return redirect(request.url)
        
        if not valid_files:
            flash('没有选择有效的图像文件。', 'danger')
            return redirect(request.url)
        
        # 处理每张图像
        results = []
        
        for file in valid_files:
            # 保存文件
            file_info = save_uploaded_file(file, 'batch')
            
            if file_info:
                # 执行识别
                try:
                    result = None
                    result_image_path = None
                    
                    if operation == 'detect':
                        result = detect_objects(file_info['file_path'])
                    elif operation == 'face_detect':
                        result = detect_faces(file_info['file_path'])
                    elif operation == 'feature_extract':
                        result = extract_image_features(file_info['file_path'])
                    
                    # 标注结果
                    if result and result.get('success'):
                        result_image_path = get_result_path(file_info['saved_filename'], f'batch_{operation}')
                        annotate_image(
                            file_info['file_path'], result_image_path,
                            'detection_result',
                            detection_result=result,
                            operation_type=operation
                        )
                    
                    # 保存到历史记录
                    if result:
                        history = RecognitionHistory(
                            user_id=current_user.id,
                            original_filename=file_info['original_filename'],
                            saved_filename=file_info['saved_filename'],
                            file_path=file_info['file_path'],
                            operation_type=f'batch_{operation}',
                            recognition_result=json.dumps(result, ensure_ascii=False),
                            result_image_path=result_image_path
                        )
                        db.session.add(history)
                        
                        results.append({
                            'file_info': file_info,
                            'result': result,
                            'result_image_path': result_image_path,
                            'success': result.get('success', False)
                        })
                    else:
                        results.append({
                            'file_info': file_info,
                            'result': {'success': False, 'error': '处理失败'},
                            'success': False
                        })
                        
                except Exception as e:
                    results.append({
                        'file_info': file_info,
                        'result': {'success': False, 'error': str(e)},
                        'success': False
                    })
        
        db.session.commit()
        
        # 统计结果
        success_count = sum(1 for r in results if r['success'])
        fail_count = len(results) - success_count
        
        return render_template(
            'image/batch_result.html',
            results=results,
            operation=operation,
            success_count=success_count,
            fail_count=fail_count,
            total_count=len(results)
        )
    
    # GET请求，显示批量上传表单
    max_images = current_app.config.get('BATCH_MAX_IMAGES', 20)
    return render_template('image/batch.html', max_images=max_images)


@image_bp.route('/result/<int:history_id>')
@login_required
def view_result(history_id):
    """
    查看历史识别结果
    
    Args:
        history_id: 历史记录ID
    """
    history = RecognitionHistory.query.get_or_404(history_id)
    
    # 检查是否是当前用户的记录
    if history.user_id != current_user.id and not current_user.has_role('admin'):
        flash('您没有权限查看此记录。', 'danger')
        return redirect(url_for('history.list'))
    
    # 解析结果
    try:
        result = json.loads(history.recognition_result) if history.recognition_result else {}
    except:
        result = {}
    
    return render_template(
        'image/result.html',
        filename=history.saved_filename,
        operation=history.operation_type,
        operation_type=history.operation_type,
        result=result,
        result_image_path=history.result_image_path,
        history_id=history.id
    )


@image_bp.route('/uploads/<filename>')
@login_required
def uploaded_file(filename):
    """
    提供上传文件访问
    
    Args:
        filename: 文件名
    """
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], filename)


@image_bp.route('/results/<filename>')
@login_required
def result_file(filename):
    """
    提供结果图像访问
    
    Args:
        filename: 文件名
    """
    return send_from_directory(current_app.config['RESULT_FOLDER'], filename)
