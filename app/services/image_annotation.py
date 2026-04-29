"""
图像识别与特征提取系统 - 图像标注服务
实现在图像上标注识别结果、绘制边界框、添加标签等功能
"""
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


class ImageAnnotator:
    """
    图像标注器
    支持多种标注功能：
    1. 绘制边界框（Bounding Box）
    2. 添加文字标签
    3. 绘制关键点
    4. 绘制多边形/轮廓
    5. 绘制分割掩码
    """
    
    # 默认颜色列表（用于标注不同类别的物体）
    DEFAULT_COLORS = [
        (255, 0, 0),      # 红色
        (0, 255, 0),      # 绿色
        (0, 0, 255),      # 蓝色
        (255, 255, 0),    # 青色
        (255, 0, 255),    # 品红
        (0, 255, 255),    # 黄色
        (255, 128, 0),    # 橙色
        (128, 0, 255),    # 紫色
        (0, 128, 255),    # 天蓝色
        (255, 0, 128),    # 粉红色
    ]
    
    def __init__(self):
        """初始化图像标注器"""
        pass
    
    def _get_color(self, index, colors=None):
        """
        根据索引获取颜色
        
        Args:
            index: 颜色索引
            colors: 自定义颜色列表
            
        Returns:
            tuple: RGB颜色元组
        """
        color_list = colors if colors else self.DEFAULT_COLORS
        return color_list[index % len(color_list)]
    
    def draw_bounding_boxes(self, image_path, output_path, detections, 
                              show_labels=True, show_confidence=True,
                              box_thickness=2, font_size=16, colors=None):
        """
        在图像上绘制边界框和标签
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            detections: 检测结果列表，每个元素包含:
                - bounding_box: {'x1', 'y1', 'x2', 'y2'} 或 {'x', 'y', 'width', 'height'}
                - label: 标签名称
                - label_cn: 中文标签（可选）
                - confidence: 置信度（可选）
            show_labels: 是否显示标签
            show_confidence: 是否显示置信度
            box_thickness: 边界框线条粗细
            font_size: 字体大小
            colors: 自定义颜色列表
            
        Returns:
            dict: 标注结果
        """
        try:
            # 读取图像
            img = cv2.imread(image_path)
            if img is None:
                # 尝试用PIL读取
                pil_img = Image.open(image_path)
                img = np.array(pil_img)
                if len(img.shape) == 3:
                    img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
            
            if img is None:
                return {
                    'success': False,
                    'error': '无法读取图像'
                }
            
            # 获取图像尺寸
            height, width = img.shape[:2]
            
            # 遍历检测结果并绘制
            for idx, detection in enumerate(detections):
                # 获取边界框
                bbox = detection.get('bounding_box', {})
                
                if 'x1' in bbox and 'y1' in bbox and 'x2' in bbox and 'y2' in bbox:
                    x1, y1, x2, y2 = int(bbox['x1']), int(bbox['y1']), int(bbox['x2']), int(bbox['y2'])
                elif 'x' in bbox and 'y' in bbox and 'width' in bbox and 'height' in bbox:
                    x1, y1 = int(bbox['x']), int(bbox['y'])
                    x2, y2 = x1 + int(bbox['width']), y1 + int(bbox['height'])
                else:
                    continue  # 跳过无效的边界框
                
                # 确保边界框在图像范围内
                x1 = max(0, x1)
                y1 = max(0, y1)
                x2 = min(width, x2)
                y2 = min(height, y2)
                
                if x1 >= x2 or y1 >= y2:
                    continue
                
                # 获取颜色
                color = self._get_color(idx, colors)
                
                # 绘制边界框
                cv2.rectangle(img, (x1, y1), (x2, y2), color, box_thickness)
                
                # 构建标签文本
                if show_labels:
                    label = detection.get('label_cn', detection.get('label', 'object'))
                    confidence = detection.get('confidence', None)
                    
                    text_parts = [label]
                    if show_confidence and confidence is not None:
                        text_parts.append(f'{confidence:.2f}')
                    
                    text = ' '.join(text_parts)
                    
                    # 绘制标签背景
                    font = cv2.FONT_HERSHEY_SIMPLEX
                    text_scale = font_size / 30.0  # 调整文本大小
                    
                    (text_width, text_height), baseline = cv2.getTextSize(
                        text, font, text_scale, box_thickness
                    )
                    
                    # 标签背景位置
                    bg_x1 = x1
                    bg_y1 = y1 - text_height - baseline - 5
                    bg_x2 = x1 + text_width + 10
                    bg_y2 = y1
                    
                    # 确保背景在图像内
                    if bg_y1 < 0:
                        # 如果顶部空间不足，将标签放在边界框内部
                        bg_y1 = y1
                        bg_y2 = y1 + text_height + baseline + 5
                    
                    # 绘制标签背景（实心矩形）
                    cv2.rectangle(img, (bg_x1, bg_y1), (bg_x2, bg_y2), color, -1)
                    
                    # 绘制文本
                    text_y = bg_y1 + text_height + 2 if bg_y1 < y1 else bg_y2 - baseline - 2
                    cv2.putText(
                        img, text, (bg_x1 + 5, text_y),
                        font, text_scale, (255, 255, 255), box_thickness
                    )
            
            # 保存标注后的图像
            cv2.imwrite(output_path, img)
            
            return {
                'success': True,
                'operation': 'draw_bounding_boxes',
                'num_detections': len(detections),
                'output_path': output_path
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def draw_keypoints(self, image_path, output_path, keypoints, 
                        point_color=(0, 255, 0), point_radius=3,
                        connect_lines=True, line_color=(255, 0, 0), line_thickness=1):
        """
        在图像上绘制关键点
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            keypoints: 关键点列表，每个点是 {'x', 'y'} 或 (x, y)
            point_color: 点颜色
            point_radius: 点半径
            connect_lines: 是否用线连接相邻点
            line_color: 线条颜色
            line_thickness: 线条粗细
            
        Returns:
            dict: 标注结果
        """
        try:
            # 读取图像
            img = cv2.imread(image_path)
            if img is None:
                return {
                    'success': False,
                    'error': '无法读取图像'
                }
            
            # 转换关键点格式
            points = []
            for kp in keypoints:
                if isinstance(kp, dict):
                    x, y = kp.get('x'), kp.get('y')
                elif isinstance(kp, (list, tuple)) and len(kp) >= 2:
                    x, y = kp[0], kp[1]
                else:
                    continue
                
                if x is not None and y is not None:
                    points.append((int(x), int(y)))
            
            # 绘制连接线
            if connect_lines and len(points) > 1:
                for i in range(len(points) - 1):
                    cv2.line(img, points[i], points[i + 1], line_color, line_thickness)
            
            # 绘制关键点
            for point in points:
                cv2.circle(img, point, point_radius, point_color, -1)
            
            # 保存图像
            cv2.imwrite(output_path, img)
            
            return {
                'success': True,
                'operation': 'draw_keypoints',
                'num_keypoints': len(points),
                'output_path': output_path
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def draw_face_landmarks(self, image_path, output_path, face_detections,
                              point_color=(0, 255, 0), point_radius=2):
        """
        在图像上绘制人脸关键点（如果有）
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            face_detections: 人脸检测结果列表
            point_color: 点颜色
            point_radius: 点半径
            
        Returns:
            dict: 标注结果
        """
        try:
            # 首先绘制人脸边界框
            bbox_detections = []
            all_landmarks = []
            
            for face in face_detections:
                # 准备边界框数据
                bbox_detections.append({
                    'bounding_box': face.get('bounding_box', {}),
                    'label': 'face',
                    'label_cn': '人脸',
                    'confidence': face.get('confidence', 0.8)
                })
                
                # 收集关键点
                landmarks = face.get('landmarks', face.get('keypoints', []))
                all_landmarks.extend(landmarks)
            
            # 先绘制边界框
            bbox_result = self.draw_bounding_boxes(
                image_path, output_path, bbox_detections,
                show_labels=True, show_confidence=True
            )
            
            if not bbox_result['success']:
                return bbox_result
            
            # 如果有关键点，绘制关键点
            if all_landmarks:
                kp_result = self.draw_keypoints(
                    output_path, output_path, all_landmarks,
                    point_color=point_color, point_radius=point_radius,
                    connect_lines=False
                )
            
            return {
                'success': True,
                'operation': 'draw_face_landmarks',
                'num_faces': len(face_detections),
                'num_landmarks': len(all_landmarks),
                'output_path': output_path
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def add_text_overlay(self, image_path, output_path, texts,
                          font_size=24, font_color=(255, 255, 255),
                          bg_color=(0, 0, 0), bg_alpha=0.7,
                          position='top_left', padding=10):
        """
        在图像上添加文字叠加层
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            texts: 文本列表，每个元素是字符串
            font_size: 字体大小
            font_color: 字体颜色 (RGB)
            bg_color: 背景颜色 (RGB)
            bg_alpha: 背景透明度 (0-1)
            position: 位置
                'top_left', 'top_center', 'top_right',
                'bottom_left', 'bottom_center', 'bottom_right'
            padding: 内边距（像素）
            
        Returns:
            dict: 标注结果
        """
        try:
            # 使用PIL来处理文字（支持更好的字体渲染）
            pil_img = Image.open(image_path)
            draw = ImageDraw.Draw(pil_img, 'RGBA')
            
            width, height = pil_img.size
            
            # 尝试加载中文字体
            font = None
            try:
                # 尝试加载系统字体
                font_paths = [
                    'C:/Windows/Fonts/msyh.ttc',  # 微软雅黑
                    'C:/Windows/Fonts/simhei.ttf',  # 黑体
                    'C:/Windows/Fonts/simsun.ttc',  # 宋体
                    '/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf',  # Linux
                    '/System/Library/Fonts/PingFang.ttc'  # macOS
                ]
                
                for font_path in font_paths:
                    if os.path.exists(font_path):
                        font = ImageFont.truetype(font_path, font_size)
                        break
            except:
                pass
            
            if font is None:
                # 使用默认字体
                font = ImageFont.load_default()
            
            # 计算所有文本的总高度和最大宽度
            total_height = 0
            max_width = 0
            text_sizes = []
            
            for text in texts:
                try:
                    bbox = draw.textbbox((0, 0), text, font=font)
                    text_width = bbox[2] - bbox[0]
                    text_height = bbox[3] - bbox[1]
                except:
                    # 备用方法
                    text_width, text_height = draw.textsize(text, font=font)
                
                text_sizes.append((text_width, text_height))
                total_height += text_height + 5  # 5像素行间距
                max_width = max(max_width, text_width)
            
            # 减去最后一行的间距
            total_height -= 5
            
            # 计算背景位置
            bg_width = max_width + padding * 2
            bg_height = total_height + padding * 2
            
            # 根据位置确定背景坐标
            if position == 'top_left':
                bg_x = padding
                bg_y = padding
            elif position == 'top_center':
                bg_x = (width - bg_width) // 2
                bg_y = padding
            elif position == 'top_right':
                bg_x = width - bg_width - padding
                bg_y = padding
            elif position == 'bottom_left':
                bg_x = padding
                bg_y = height - bg_height - padding
            elif position == 'bottom_center':
                bg_x = (width - bg_width) // 2
                bg_y = height - bg_height - padding
            elif position == 'bottom_right':
                bg_x = width - bg_width - padding
                bg_y = height - bg_height - padding
            else:
                bg_x = padding
                bg_y = padding
            
            # 绘制半透明背景
            bg_color_rgba = (bg_color[0], bg_color[1], bg_color[2], int(bg_alpha * 255))
            draw.rectangle(
                [bg_x, bg_y, bg_x + bg_width, bg_y + bg_height],
                fill=bg_color_rgba
            )
            
            # 绘制文本
            current_y = bg_y + padding
            for i, text in enumerate(texts):
                text_width, text_height = text_sizes[i]
                
                # 文本位置（左对齐）
                text_x = bg_x + padding
                
                draw.text(
                    (text_x, current_y),
                    text,
                    font=font,
                    fill=font_color
                )
                
                current_y += text_height + 5
            
            # 保存图像
            pil_img.save(output_path)
            
            return {
                'success': True,
                'operation': 'add_text_overlay',
                'num_texts': len(texts),
                'position': position,
                'output_path': output_path
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def draw_comparison_result(self, image_path1, image_path2, output_path,
                                 similarity, is_similar, threshold=0.7,
                                 layout='horizontal', margin=20):
        """
        绘制两张图像的相似度对比结果
        
        Args:
            image_path1: 第一张图像路径
            image_path2: 第二张图像路径
            output_path: 输出图像路径
            similarity: 相似度值
            is_similar: 是否相似
            threshold: 相似度阈值
            layout: 布局方式 'horizontal' 或 'vertical'
            margin: 图像间距
            
        Returns:
            dict: 标注结果
        """
        try:
            # 打开两张图像
            img1 = Image.open(image_path1)
            img2 = Image.open(image_path2)
            
            # 统一尺寸（按比例缩放）
            target_size = 400
            
            def resize_to_target(img, target):
                ratio = min(target / img.width, target / img.height)
                new_size = (int(img.width * ratio), int(img.height * ratio))
                return img.resize(new_size, Image.Resampling.LANCZOS)
            
            img1_resized = resize_to_target(img1, target_size)
            img2_resized = resize_to_target(img2, target_size)
            
            # 创建画布
            if layout == 'horizontal':
                canvas_width = img1_resized.width + margin + img2_resized.width + margin * 2
                canvas_height = max(img1_resized.height, img2_resized.height) + 80  # 留出空间显示结果
            else:  # vertical
                canvas_width = max(img1_resized.width, img2_resized.width) + margin * 2
                canvas_height = img1_resized.height + margin + img2_resized.height + 80
            
            canvas = Image.new('RGB', (canvas_width, canvas_height), (255, 255, 255))
            draw = ImageDraw.Draw(canvas)
            
            # 粘贴图像
            if layout == 'horizontal':
                x1 = margin
                y1 = margin
                
                x2 = x1 + img1_resized.width + margin
                y2 = margin
                
                canvas.paste(img1_resized, (x1, y1))
                canvas.paste(img2_resized, (x2, y2))
                
                # 在图像下方绘制标签
                label_y = max(y1 + img1_resized.height, y2 + img2_resized.height) + margin
            else:
                x1 = (canvas_width - img1_resized.width) // 2
                y1 = margin
                
                x2 = (canvas_width - img2_resized.width) // 2
                y2 = y1 + img1_resized.height + margin
                
                canvas.paste(img1_resized, (x1, y1))
                canvas.paste(img2_resized, (x2, y2))
                
                label_y = y2 + img2_resized.height + margin
            
            # 尝试加载字体
            try:
                font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 16)
            except:
                font = ImageFont.load_default()
            
            # 绘制相似度信息
            result_text = f'相似度: {similarity:.4f}'
            threshold_text = f'阈值: {threshold}'
            status_text = '✓ 相似' if is_similar else '✗ 不相似'
            
            # 确定颜色
            status_color = (0, 150, 0) if is_similar else (200, 0, 0)
            
            # 绘制文本
            texts = [result_text, threshold_text, status_text]
            colors = [(50, 50, 50), (100, 100, 100), status_color]
            
            current_y = label_y
            for text, color in zip(texts, colors):
                try:
                    bbox = draw.textbbox((0, 0), text, font=font)
                    text_width = bbox[2] - bbox[0]
                except:
                    text_width = len(text) * 16
                
                text_x = (canvas_width - text_width) // 2
                draw.text((text_x, current_y), text, font=font, fill=color)
                current_y += 25
            
            # 保存图像
            canvas.save(output_path)
            
            return {
                'success': True,
                'operation': 'draw_comparison_result',
                'similarity': similarity,
                'is_similar': is_similar,
                'threshold': threshold,
                'layout': layout,
                'output_path': output_path
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def annotate_detection_result(self, image_path, output_path, detection_result, 
                                   operation_type='detect'):
        """
        根据检测结果自动标注图像
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            detection_result: 检测结果字典
            operation_type: 操作类型
                'detect': 物体检测
                'face_detect': 人脸检测
                'feature_extract': 特征提取
                
        Returns:
            dict: 标注结果
        """
        try:
            if operation_type == 'detect':
                # 物体检测：绘制边界框
                objects = detection_result.get('objects', [])
                return self.draw_bounding_boxes(image_path, output_path, objects)
                
            elif operation_type == 'face_detect':
                # 人脸检测：绘制人脸框和关键点
                faces = detection_result.get('faces', [])
                return self.draw_face_landmarks(image_path, output_path, faces)
                
            elif operation_type == 'feature_extract':
                # 特征提取：添加特征信息文本
                features = detection_result.get('features', {})
                image_info = detection_result.get('image_info', {})
                
                texts = [
                    '特征提取结果',
                    f'图像尺寸: {image_info.get("width", "?")} x {image_info.get("height", "?")}',
                    f'特征向量长度: {detection_result.get("vector_length", 0)}'
                ]
                
                # 添加颜色统计
                if 'color_histogram' in features:
                    color_stats = features['color_histogram'].get('color_stats', {})
                    mean_bgr = color_stats.get('mean_bgr', [])
                    if mean_bgr:
                        texts.append(f'平均颜色 (BGR): ({mean_bgr[0]:.1f}, {mean_bgr[1]:.1f}, {mean_bgr[2]:.1f})')
                
                return self.add_text_overlay(image_path, output_path, texts)
                
            else:
                return {
                    'success': False,
                    'error': f'不支持的操作类型: {operation_type}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }


# 创建全局实例
image_annotator = ImageAnnotator()


def annotate_image(image_path, output_path, annotation_type, **kwargs):
    """
    便捷函数：执行图像标注
    
    Args:
        image_path: 输入图像路径
        output_path: 输出图像路径
        annotation_type: 标注类型
        **kwargs: 标注参数
        
    Returns:
        dict: 标注结果
    """
    if annotation_type == 'bounding_boxes':
        return image_annotator.draw_bounding_boxes(image_path, output_path, **kwargs)
    elif annotation_type == 'keypoints':
        return image_annotator.draw_keypoints(image_path, output_path, **kwargs)
    elif annotation_type == 'face_landmarks':
        return image_annotator.draw_face_landmarks(image_path, output_path, **kwargs)
    elif annotation_type == 'text_overlay':
        return image_annotator.add_text_overlay(image_path, output_path, **kwargs)
    elif annotation_type == 'comparison':
        return image_annotator.draw_comparison_result(image_path, output_path, **kwargs)
    elif annotation_type == 'detection_result':
        return image_annotator.annotate_detection_result(image_path, output_path, **kwargs)
    else:
        return {
            'success': False,
            'error': f'不支持的标注类型: {annotation_type}'
        }
