"""
图像识别与特征提取系统 - 人脸检测服务
使用OpenCV和深度学习模型进行人脸检测
"""
import os
import cv2
import numpy as np
from PIL import Image


class FaceDetector:
    """
    人脸检测类
    支持多种人脸检测方法：
    1. Haar级联分类器（速度快，适合实时检测）
    2. DNN深度学习检测器（精度更高）
    """
    
    def __init__(self, method='haar'):
        """
        初始化人脸检测器
        
        Args:
            method: 检测方法，可选 'haar' 或 'dnn'
        """
        self.method = method
        self.face_cascade = None
        self.face_net = None
        self._init_detector()
    
    def _init_detector(self):
        """
        初始化检测器
        """
        if self.method == 'haar':
            self._init_haar_detector()
        elif self.method == 'dnn':
            self._init_dnn_detector()
    
    def _init_haar_detector(self):
        """
        初始化Haar级联分类器
        """
        try:
            # 尝试使用OpenCV内置的Haar级联分类器
            cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            
            if os.path.exists(cascade_path):
                self.face_cascade = cv2.CascadeClassifier(cascade_path)
            else:
                print(f"警告: Haar级联分类器文件不存在: {cascade_path}")
                self.face_cascade = None
                
        except Exception as e:
            print(f"警告: 初始化Haar检测器失败: {e}")
            self.face_cascade = None
    
    def _init_dnn_detector(self):
        """
        初始化DNN人脸检测器
        使用OpenCV的DNN模块加载预训练模型
        """
        try:
            # DNN模型文件路径（需要下载）
            # 这里我们使用相对路径，实际使用时需要下载模型文件
            model_dir = os.path.join(os.path.dirname(__file__), 'models')
            prototxt_path = os.path.join(model_dir, 'deploy.prototxt')
            model_path = os.path.join(model_dir, 'res10_300x300_ssd_iter_140000.caffemodel')
            
            if os.path.exists(prototxt_path) and os.path.exists(model_path):
                self.face_net = cv2.dnn.readNetFromCaffe(prototxt_path, model_path)
            else:
                print("警告: DNN模型文件不存在，将使用Haar级联分类器或模拟模式")
                # 降级到Haar级联
                self._init_haar_detector()
                
        except Exception as e:
            print(f"警告: 初始化DNN检测器失败: {e}")
            self._init_haar_detector()
    
    def detect(self, image_path, scale_factor=1.1, min_neighbors=5, min_size=(30, 30)):
        """
        检测图像中的人脸
        
        Args:
            image_path: 图像文件路径
            scale_factor: 图像缩放比例（Haar检测器参数）
            min_neighbors: 最小邻居数（Haar检测器参数）
            min_size: 最小人脸尺寸
            
        Returns:
            dict: 检测结果，包含：
                - success: 是否成功
                - faces: 检测到的人脸列表
                - count: 检测到的人脸数量
        """
        if self.method == 'dnn' and self.face_net is not None:
            return self._detect_dnn(image_path)
        elif self.face_cascade is not None:
            return self._detect_haar(image_path, scale_factor, min_neighbors, min_size)
        else:
            return self._detect_simulated(image_path)
    
    def _detect_haar(self, image_path, scale_factor, min_neighbors, min_size):
        """
        使用Haar级联分类器检测人脸
        
        Args:
            image_path: 图像文件路径
            scale_factor: 图像缩放比例
            min_neighbors: 最小邻居数
            min_size: 最小人脸尺寸
            
        Returns:
            dict: 检测结果
        """
        try:
            # 读取图像
            img = cv2.imread(image_path)
            if img is None:
                return {
                    'success': False,
                    'error': '无法读取图像文件',
                    'faces': [],
                    'count': 0
                }
            
            # 转换为灰度图
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # 检测人脸
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=scale_factor,
                minNeighbors=min_neighbors,
                minSize=min_size,
                flags=cv2.CASCADE_SCALE_IMAGE
            )
            
            detected_faces = []
            
            for i, (x, y, w, h) in enumerate(faces):
                # 计算人脸区域
                face_roi = img[y:y+h, x:x+w]
                
                # 提取人脸特征（简单的颜色直方图作为特征）
                face_features = self._extract_face_features(face_roi)
                
                detected_faces.append({
                    'id': i,
                    'bounding_box': {
                        'x': int(x),
                        'y': int(y),
                        'width': int(w),
                        'height': int(h)
                    },
                    'confidence': 0.85,  # Haar检测器不提供置信度，使用默认值
                    'features': face_features
                })
            
            return {
                'success': True,
                'faces': detected_faces,
                'count': len(detected_faces),
                'method': 'haar_cascade'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'faces': [],
                'count': 0
            }
    
    def _detect_dnn(self, image_path):
        """
        使用DNN模型检测人脸
        
        Args:
            image_path: 图像文件路径
            
        Returns:
            dict: 检测结果
        """
        try:
            # 读取图像
            img = cv2.imread(image_path)
            if img is None:
                return {
                    'success': False,
                    'error': '无法读取图像文件',
                    'faces': [],
                    'count': 0
                }
            
            h, w = img.shape[:2]
            
            # 预处理图像
            blob = cv2.dnn.blobFromImage(
                cv2.resize(img, (300, 300)),
                1.0,
                (300, 300),
                (104.0, 177.0, 123.0)
            )
            
            # 运行检测
            self.face_net.setInput(blob)
            detections = self.face_net.forward()
            
            detected_faces = []
            confidence_threshold = 0.5
            
            for i in range(detections.shape[2]):
                confidence = detections[0, 0, i, 2]
                
                if confidence > confidence_threshold:
                    # 获取边界框
                    box = detections[0, 0, i, 3:7] * np.array([w, h, w, h])
                    (x, y, x2, y2) = box.astype("int")
                    
                    # 确保坐标在图像范围内
                    x = max(0, x)
                    y = max(0, y)
                    x2 = min(w, x2)
                    y2 = min(h, y2)
                    
                    face_width = x2 - x
                    face_height = y2 - y
                    
                    # 提取人脸区域
                    face_roi = img[y:y2, x:x2]
                    
                    # 提取人脸特征
                    face_features = self._extract_face_features(face_roi)
                    
                    detected_faces.append({
                        'id': i,
                        'bounding_box': {
                            'x': int(x),
                            'y': int(y),
                            'width': int(face_width),
                            'height': int(face_height)
                        },
                        'confidence': round(float(confidence), 4),
                        'features': face_features
                    })
            
            return {
                'success': True,
                'faces': detected_faces,
                'count': len(detected_faces),
                'method': 'dnn_ssd'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'faces': [],
                'count': 0
            }
    
    def _detect_simulated(self, image_path):
        """
        模拟人脸检测（当检测器不可用时使用）
        
        Args:
            image_path: 图像文件路径
            
        Returns:
            dict: 模拟的检测结果
        """
        try:
            # 打开图像获取尺寸
            img = Image.open(image_path)
            width, height = img.size
            
            import random
            random.seed(hash(image_path) % 1000)
            
            # 模拟检测0-3个人脸
            num_faces = random.randint(0, 3)
            
            detected_faces = []
            
            for i in range(num_faces):
                # 随机生成人脸区域
                face_width = random.randint(width // 8, width // 3)
                face_height = random.randint(height // 8, height // 3)
                
                x = random.randint(0, width - face_width)
                y = random.randint(0, height - face_height)
                
                # 随机置信度
                confidence = random.uniform(0.6, 0.95)
                
                # 生成模拟特征
                face_features = {
                    'color_histogram': [random.random() for _ in range(256)],
                    'edge_density': random.random(),
                    'aspect_ratio': face_width / face_height
                }
                
                detected_faces.append({
                    'id': i,
                    'bounding_box': {
                        'x': x,
                        'y': y,
                        'width': face_width,
                        'height': face_height
                    },
                    'confidence': round(confidence, 4),
                    'features': face_features
                })
            
            return {
                'success': True,
                'faces': detected_faces,
                'count': len(detected_faces),
                'method': 'simulated',
                'note': '使用模拟模式（检测器不可用）'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'faces': [],
                'count': 0
            }
    
    def _extract_face_features(self, face_image):
        """
        提取人脸特征
        
        Args:
            face_image: 人脸区域图像（BGR格式）
            
        Returns:
            dict: 人脸特征字典
        """
        try:
            # 转换为灰度图
            gray = cv2.cvtColor(face_image, cv2.COLOR_BGR2GRAY)
            
            # 计算颜色直方图（BGR）
            hist_b = cv2.calcHist([face_image], [0], None, [256], [0, 256]).flatten()
            hist_g = cv2.calcHist([face_image], [1], None, [256], [0, 256]).flatten()
            hist_r = cv2.calcHist([face_image], [2], None, [256], [0, 256]).flatten()
            
            # 归一化直方图
            hist_b = hist_b / (hist_b.sum() + 1e-10)
            hist_g = hist_g / (hist_g.sum() + 1e-10)
            hist_r = hist_r / (hist_r.sum() + 1e-10)
            
            # 计算边缘密度
            edges = cv2.Canny(gray, 50, 150)
            edge_density = edges.sum() / (edges.size * 255)
            
            # 计算人脸尺寸特征
            h, w = face_image.shape[:2]
            aspect_ratio = w / h
            area = w * h
            
            return {
                'color_histogram_b': hist_b.tolist(),
                'color_histogram_g': hist_g.tolist(),
                'color_histogram_r': hist_r.tolist(),
                'edge_density': float(edge_density),
                'aspect_ratio': float(aspect_ratio),
                'area': int(area)
            }
            
        except Exception as e:
            return {
                'error': str(e)
            }
    
    def extract_face_encodings(self, image_path):
        """
        提取人脸编码（用于人脸对比）
        
        Args:
            image_path: 图像文件路径
            
        Returns:
            list: 人脸编码列表
        """
        # 先检测人脸
        detection_result = self.detect(image_path)
        
        if not detection_result['success'] or detection_result['count'] == 0:
            return []
        
        encodings = []
        
        for face in detection_result['faces']:
            # 使用特征作为编码
            features = face.get('features', {})
            
            # 构建编码向量
            encoding = []
            
            # 添加颜色直方图特征
            if 'color_histogram_b' in features:
                encoding.extend(features['color_histogram_b'][::8])  # 降采样
            if 'color_histogram_g' in features:
                encoding.extend(features['color_histogram_g'][::8])
            if 'color_histogram_r' in features:
                encoding.extend(features['color_histogram_r'][::8])
            
            # 添加其他特征
            encoding.append(features.get('edge_density', 0))
            encoding.append(features.get('aspect_ratio', 0))
            
            encodings.append(np.array(encoding))
        
        return encodings


# 创建全局人脸检测器实例
face_detector = FaceDetector(method='haar')


def detect_faces(image_path, method='haar'):
    """
    便捷函数：检测图像中的人脸
    
    Args:
        image_path: 图像文件路径
        method: 检测方法
        
    Returns:
        dict: 检测结果
    """
    if method != face_detector.method:
        global face_detector
        face_detector = FaceDetector(method=method)
    
    return face_detector.detect(image_path)


def compare_faces(encoding1, encoding2, tolerance=0.6):
    """
    比较两个人脸编码是否为同一人
    
    Args:
        encoding1: 第一个人脸编码
        encoding2: 第二个人脸编码
        tolerance: 容差阈值，越小越严格
        
    Returns:
        tuple: (是否匹配, 相似度)
    """
    try:
        # 计算余弦相似度
        if len(encoding1) != len(encoding2):
            return False, 0.0
        
        # 归一化
        norm1 = np.linalg.norm(encoding1)
        norm2 = np.linalg.norm(encoding2)
        
        if norm1 == 0 or norm2 == 0:
            return False, 0.0
        
        encoding1_normalized = encoding1 / norm1
        encoding2_normalized = encoding2 / norm2
        
        # 计算余弦相似度
        similarity = np.dot(encoding1_normalized, encoding2_normalized)
        
        # 计算欧氏距离
        distance = np.linalg.norm(encoding1 - encoding2)
        
        # 判断是否匹配
        is_match = distance <= tolerance or similarity >= (1 - tolerance)
        
        return is_match, float(similarity)
        
    except Exception as e:
        return False, 0.0
