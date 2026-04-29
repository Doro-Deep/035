"""
图像识别与特征提取系统 - 图像预处理服务
实现图像裁剪、缩放、旋转、格式转换等预处理功能
"""
import os
import cv2
import numpy as np
from PIL import Image


class ImagePreprocessor:
    """
    图像预处理器
    支持多种图像预处理操作：
    1. 缩放（resize）
    2. 裁剪（crop）
    3. 旋转（rotate）
    4. 翻转（flip）
    5. 亮度/对比度调整
    6. 灰度化
    7. 模糊/锐化
    8. 格式转换
    """
    
    def __init__(self):
        """初始化图像预处理器"""
        pass
    
    def resize(self, image_path, output_path, width=None, height=None, 
               keep_aspect_ratio=True, interpolation='bicubic'):
        """
        缩放图像
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            width: 目标宽度（像素）
            height: 目标高度（像素）
            keep_aspect_ratio: 是否保持宽高比
            interpolation: 插值方法
                可选: 'nearest', 'bilinear', 'bicubic', 'lanczos'
                
        Returns:
            dict: 处理结果
        """
        try:
            # 读取图像
            img = Image.open(image_path)
            original_width, original_height = img.size
            
            # 确定目标尺寸
            if width is None and height is None:
                return {
                    'success': False,
                    'error': '必须指定宽度或高度'
                }
            
            if keep_aspect_ratio:
                # 计算缩放比例
                if width is None:
                    ratio = height / original_height
                    width = int(original_width * ratio)
                elif height is None:
                    ratio = width / original_width
                    height = int(original_height * ratio)
                else:
                    # 同时指定宽高时，使用较小的比例
                    ratio_w = width / original_width
                    ratio_h = height / original_height
                    ratio = min(ratio_w, ratio_h)
                    width = int(original_width * ratio)
                    height = int(original_height * ratio)
            else:
                # 不保持宽高比，使用指定尺寸
                width = width if width else original_width
                height = height if height else original_height
            
            # 选择插值方法
            interp_methods = {
                'nearest': Image.NEAREST,
                'bilinear': Image.BILINEAR,
                'bicubic': Image.BICUBIC,
                'lanczos': Image.LANCZOS
            }
            interp = interp_methods.get(interpolation, Image.BICUBIC)
            
            # 缩放图像
            resized_img = img.resize((width, height), interp)
            
            # 保存图像
            resized_img.save(output_path)
            
            return {
                'success': True,
                'operation': 'resize',
                'original_size': {
                    'width': original_width,
                    'height': original_height
                },
                'new_size': {
                    'width': width,
                    'height': height
                },
                'keep_aspect_ratio': keep_aspect_ratio,
                'interpolation': interpolation,
                'output_path': output_path
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def crop(self, image_path, output_path, x, y, width, height):
        """
        裁剪图像
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            x: 裁剪区域左上角x坐标
            y: 裁剪区域左上角y坐标
            width: 裁剪宽度
            height: 裁剪高度
            
        Returns:
            dict: 处理结果
        """
        try:
            # 读取图像
            img = Image.open(image_path)
            original_width, original_height = img.size
            
            # 计算裁剪区域
            left = x
            upper = y
            right = x + width
            lower = y + height
            
            # 确保裁剪区域在图像范围内
            left = max(0, left)
            upper = max(0, upper)
            right = min(original_width, right)
            lower = min(original_height, lower)
            
            if left >= right or upper >= lower:
                return {
                    'success': False,
                    'error': '无效的裁剪区域'
                }
            
            # 裁剪图像
            cropped_img = img.crop((left, upper, right, lower))
            
            # 保存图像
            cropped_img.save(output_path)
            
            return {
                'success': True,
                'operation': 'crop',
                'original_size': {
                    'width': original_width,
                    'height': original_height
                },
                'crop_region': {
                    'x': left,
                    'y': upper,
                    'width': right - left,
                    'height': lower - upper
                },
                'output_path': output_path
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def rotate(self, image_path, output_path, angle, expand=True, center=None):
        """
        旋转图像
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            angle: 旋转角度（度，逆时针为正）
            expand: 是否扩展画布以适应旋转后的图像
            center: 旋转中心点 (x, y)，默认为图像中心
            
        Returns:
            dict: 处理结果
        """
        try:
            # 读取图像
            img = Image.open(image_path)
            original_width, original_height = img.size
            
            # 旋转图像
            rotated_img = img.rotate(angle, expand=expand, center=center, resample=Image.BICUBIC)
            
            # 保存图像
            rotated_img.save(output_path)
            
            new_width, new_height = rotated_img.size
            
            return {
                'success': True,
                'operation': 'rotate',
                'original_size': {
                    'width': original_width,
                    'height': original_height
                },
                'new_size': {
                    'width': new_width,
                    'height': new_height
                },
                'angle': angle,
                'expand': expand,
                'output_path': output_path
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def flip(self, image_path, output_path, mode='horizontal'):
        """
        翻转图像
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            mode: 翻转模式
                'horizontal': 水平翻转
                'vertical': 垂直翻转
                'both': 水平和垂直翻转
                
        Returns:
            dict: 处理结果
        """
        try:
            # 读取图像
            img = Image.open(image_path)
            original_width, original_height = img.size
            
            # 根据模式翻转
            if mode == 'horizontal':
                flipped_img = img.transpose(Image.FLIP_LEFT_RIGHT)
            elif mode == 'vertical':
                flipped_img = img.transpose(Image.FLIP_TOP_BOTTOM)
            elif mode == 'both':
                flipped_img = img.transpose(Image.FLIP_LEFT_RIGHT).transpose(Image.FLIP_TOP_BOTTOM)
            else:
                return {
                    'success': False,
                    'error': f'不支持的翻转模式: {mode}'
                }
            
            # 保存图像
            flipped_img.save(output_path)
            
            return {
                'success': True,
                'operation': 'flip',
                'original_size': {
                    'width': original_width,
                    'height': original_height
                },
                'mode': mode,
                'output_path': output_path
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def grayscale(self, image_path, output_path):
        """
        将图像转换为灰度图
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            
        Returns:
            dict: 处理结果
        """
        try:
            # 读取图像
            img = Image.open(image_path)
            original_width, original_height = img.size
            
            # 转换为灰度图
            gray_img = img.convert('L')
            
            # 保存图像
            gray_img.save(output_path)
            
            return {
                'success': True,
                'operation': 'grayscale',
                'original_size': {
                    'width': original_width,
                    'height': original_height
                },
                'output_path': output_path
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def adjust_brightness_contrast(self, image_path, output_path, brightness=0, contrast=0):
        """
        调整图像亮度和对比度
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            brightness: 亮度调整值（-100到100，0为不变）
            contrast: 对比度调整值（-100到100，0为不变）
            
        Returns:
            dict: 处理结果
        """
        try:
            # 读取图像（使用OpenCV以便更好地处理亮度对比度）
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
            
            original_height, original_width = img.shape[:2]
            
            # 调整对比度
            # 公式: new_pixel = alpha * pixel + beta
            # alpha = 1 + contrast/100 (对比度因子)
            # beta = brightness (亮度偏移)
            
            alpha = 1.0 + contrast / 100.0
            beta = brightness
            
            # 限制alpha范围，避免过大
            alpha = max(0.5, min(3.0, alpha))
            
            # 应用调整
            adjusted = cv2.convertScaleAbs(img, alpha=alpha, beta=beta)
            
            # 保存图像
            cv2.imwrite(output_path, adjusted)
            
            return {
                'success': True,
                'operation': 'adjust_brightness_contrast',
                'original_size': {
                    'width': original_width,
                    'height': original_height
                },
                'brightness': brightness,
                'contrast': contrast,
                'alpha': alpha,
                'beta': beta,
                'output_path': output_path
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def blur(self, image_path, output_path, kernel_size=5, blur_type='gaussian'):
        """
        模糊图像
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            kernel_size: 卷积核大小（必须为奇数）
            blur_type: 模糊类型
                'gaussian': 高斯模糊
                'average': 平均模糊
                'median': 中值模糊
                
        Returns:
            dict: 处理结果
        """
        try:
            # 确保kernel_size为奇数
            if kernel_size % 2 == 0:
                kernel_size += 1
            
            # 读取图像
            img = cv2.imread(image_path)
            if img is None:
                return {
                    'success': False,
                    'error': '无法读取图像'
                }
            
            original_height, original_width = img.shape[:2]
            
            # 应用模糊
            if blur_type == 'gaussian':
                blurred = cv2.GaussianBlur(img, (kernel_size, kernel_size), 0)
            elif blur_type == 'average':
                blurred = cv2.blur(img, (kernel_size, kernel_size))
            elif blur_type == 'median':
                blurred = cv2.medianBlur(img, kernel_size)
            else:
                return {
                    'success': False,
                    'error': f'不支持的模糊类型: {blur_type}'
                }
            
            # 保存图像
            cv2.imwrite(output_path, blurred)
            
            return {
                'success': True,
                'operation': 'blur',
                'original_size': {
                    'width': original_width,
                    'height': original_height
                },
                'kernel_size': kernel_size,
                'blur_type': blur_type,
                'output_path': output_path
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def sharpen(self, image_path, output_path, intensity=1.0):
        """
        锐化图像
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            intensity: 锐化强度（1.0为标准锐化）
            
        Returns:
            dict: 处理结果
        """
        try:
            # 读取图像
            img = cv2.imread(image_path)
            if img is None:
                return {
                    'success': False,
                    'error': '无法读取图像'
                }
            
            original_height, original_width = img.shape[:2]
            
            # 创建锐化卷积核
            # 标准3x3锐化核
            kernel = np.array([
                [-1, -1, -1],
                [-1, 9, -1],
                [-1, -1, -1]
            ], dtype=np.float32)
            
            # 调整强度
            kernel = kernel * intensity
            
            # 应用锐化
            sharpened = cv2.filter2D(img, -1, kernel)
            
            # 保存图像
            cv2.imwrite(output_path, sharpened)
            
            return {
                'success': True,
                'operation': 'sharpen',
                'original_size': {
                    'width': original_width,
                    'height': original_height
                },
                'intensity': intensity,
                'output_path': output_path
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def convert_format(self, image_path, output_path, target_format=None, quality=95):
        """
        转换图像格式
        
        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            target_format: 目标格式（如 'JPEG', 'PNG', 'GIF', 'BMP', 'WEBP'）
                           如果为None，则根据output_path的扩展名推断
            quality: 压缩质量（JPEG和WEBP格式适用，0-100）
            
        Returns:
            dict: 处理结果
        """
        try:
            # 读取图像
            img = Image.open(image_path)
            original_width, original_height = img.size
            original_format = img.format
            
            # 确定目标格式
            if target_format is None:
                # 从输出路径推断
                ext = os.path.splitext(output_path)[1].lower()
                format_map = {
                    '.jpg': 'JPEG',
                    '.jpeg': 'JPEG',
                    '.png': 'PNG',
                    '.gif': 'GIF',
                    '.bmp': 'BMP',
                    '.webp': 'WEBP'
                }
                target_format = format_map.get(ext, 'PNG')
            
            # 保存图像
            save_kwargs = {}
            
            if target_format in ['JPEG', 'WEBP']:
                save_kwargs['quality'] = quality
            
            if target_format == 'JPEG' and img.mode in ('RGBA', 'LA'):
                # JPEG不支持透明度，需要转换
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'RGBA':
                    background.paste(img, mask=img.split()[3])
                else:
                    background.paste(img, mask=img.split()[1])
                img = background
            
            img.save(output_path, format=target_format, **save_kwargs)
            
            return {
                'success': True,
                'operation': 'convert_format',
                'original_size': {
                    'width': original_width,
                    'height': original_height
                },
                'original_format': original_format,
                'target_format': target_format,
                'quality': quality if target_format in ['JPEG', 'WEBP'] else None,
                'output_path': output_path
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def batch_process(self, image_paths, output_dir, operations):
        """
        批量处理图像
        
        Args:
            image_paths: 图像路径列表
            output_dir: 输出目录
            operations: 操作列表，每个元素是包含操作类型和参数的字典
                例如: [
                    {'type': 'resize', 'params': {'width': 800}},
                    {'type': 'grayscale', 'params': {}}
                ]
                
        Returns:
            dict: 批量处理结果
        """
        try:
            os.makedirs(output_dir, exist_ok=True)
            
            results = []
            
            for image_path in image_paths:
                filename = os.path.basename(image_path)
                name, ext = os.path.splitext(filename)
                
                current_path = image_path
                
                for op in operations:
                    op_type = op.get('type')
                    params = op.get('params', {})
                    
                    # 生成临时输出路径
                    temp_filename = f"{name}_{op_type}{ext}"
                    temp_output = os.path.join(output_dir, temp_filename)
                    
                    # 执行操作
                    if op_type == 'resize':
                        result = self.resize(current_path, temp_output, **params)
                    elif op_type == 'crop':
                        result = self.crop(current_path, temp_output, **params)
                    elif op_type == 'rotate':
                        result = self.rotate(current_path, temp_output, **params)
                    elif op_type == 'flip':
                        result = self.flip(current_path, temp_output, **params)
                    elif op_type == 'grayscale':
                        result = self.grayscale(current_path, temp_output)
                    elif op_type == 'brightness_contrast':
                        result = self.adjust_brightness_contrast(current_path, temp_output, **params)
                    elif op_type == 'blur':
                        result = self.blur(current_path, temp_output, **params)
                    elif op_type == 'sharpen':
                        result = self.sharpen(current_path, temp_output, **params)
                    else:
                        result = {'success': False, 'error': f'不支持的操作类型: {op_type}'}
                    
                    if result.get('success'):
                        current_path = temp_output
                    else:
                        results.append({
                            'original_path': image_path,
                            'operation': op_type,
                            'success': False,
                            'error': result.get('error', '未知错误')
                        })
                        break
                
                else:
                    # 所有操作完成
                    final_filename = f"{name}_processed{ext}"
                    final_output = os.path.join(output_dir, final_filename)
                    
                    # 如果当前路径不是最终路径，重命名
                    if current_path != final_output:
                        if os.path.exists(current_path):
                            import shutil
                            shutil.move(current_path, final_output)
                    
                    results.append({
                        'original_path': image_path,
                        'output_path': final_output,
                        'operations_applied': len(operations),
                        'success': True
                    })
            
            return {
                'success': True,
                'total_images': len(image_paths),
                'successful': sum(1 for r in results if r.get('success')),
                'failed': sum(1 for r in results if not r.get('success')),
                'results': results
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }


# 创建全局实例
image_preprocessor = ImagePreprocessor()


def preprocess_image(image_path, operation, **kwargs):
    """
    便捷函数：执行单个图像预处理操作
    
    Args:
        image_path: 输入图像路径
        operation: 操作类型
        **kwargs: 操作参数
        
    Returns:
        dict: 处理结果
    """
    if operation == 'resize':
        return image_preprocessor.resize(image_path, **kwargs)
    elif operation == 'crop':
        return image_preprocessor.crop(image_path, **kwargs)
    elif operation == 'rotate':
        return image_preprocessor.rotate(image_path, **kwargs)
    elif operation == 'flip':
        return image_preprocessor.flip(image_path, **kwargs)
    elif operation == 'grayscale':
        return image_preprocessor.grayscale(image_path, **kwargs)
    elif operation == 'brightness_contrast':
        return image_preprocessor.adjust_brightness_contrast(image_path, **kwargs)
    elif operation == 'blur':
        return image_preprocessor.blur(image_path, **kwargs)
    elif operation == 'sharpen':
        return image_preprocessor.sharpen(image_path, **kwargs)
    elif operation == 'convert_format':
        return image_preprocessor.convert_format(image_path, **kwargs)
    else:
        return {
            'success': False,
            'error': f'不支持的操作类型: {operation}'
        }
