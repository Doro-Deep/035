"""
图像识别与特征提取系统 - 物体识别服务
使用YOLOv8模型进行物体识别
"""
import os
import json
import numpy as np
from PIL import Image
import cv2


class ObjectDetector:
    """
    物体识别类
    使用YOLOv8模型进行图像中的物体检测和识别
    """
    
    # COCO数据集类别标签（YOLOv8默认使用）
    COCO_CLASSES = [
        'person', 'bicycle', 'car', 'motorcycle', 'airplane', 'bus', 'train', 'truck',
        'boat', 'traffic light', 'fire hydrant', 'stop sign', 'parking meter', 'bench',
        'bird', 'cat', 'dog', 'horse', 'sheep', 'cow', 'elephant', 'bear', 'zebra',
        'giraffe', 'backpack', 'umbrella', 'handbag', 'tie', 'suitcase', 'frisbee',
        'skis', 'snowboard', 'sports ball', 'kite', 'baseball bat', 'baseball glove',
        'skateboard', 'surfboard', 'tennis racket', 'bottle', 'wine glass', 'cup',
        'fork', 'knife', 'spoon', 'bowl', 'banana', 'apple', 'sandwich', 'orange',
        'broccoli', 'carrot', 'hot dog', 'pizza', 'donut', 'cake', 'chair', 'couch',
        'potted plant', 'bed', 'dining table', 'toilet', 'tv', 'laptop', 'mouse',
        'remote', 'keyboard', 'cell phone', 'microwave', 'oven', 'toaster', 'sink',
        'refrigerator', 'book', 'clock', 'vase', 'scissors', 'teddy bear', 'hair drier',
        'toothbrush'
    ]
    
    # 中文标签映射
    CHINESE_LABELS = {
        'person': '人', 'bicycle': '自行车', 'car': '汽车', 'motorcycle': '摩托车',
        'airplane': '飞机', 'bus': '公交车', 'train': '火车', 'truck': '卡车',
        'boat': '船', 'traffic light': '交通灯', 'fire hydrant': '消防栓',
        'stop sign': '停止标志', 'parking meter': '停车计时器', 'bench': '长凳',
        'bird': '鸟', 'cat': '猫', 'dog': '狗', 'horse': '马', 'sheep': '羊',
        'cow': '牛', 'elephant': '大象', 'bear': '熊', 'zebra': '斑马',
        'giraffe': '长颈鹿', 'backpack': '背包', 'umbrella': '雨伞',
        'handbag': '手提包', 'tie': '领带', 'suitcase': '行李箱', 'frisbee': '飞盘',
        'skis': '滑雪板', 'snowboard': '滑雪板', 'sports ball': '运动球',
        'kite': '风筝', 'baseball bat': '棒球棒', 'baseball glove': '棒球手套',
        'skateboard': '滑板', 'surfboard': '冲浪板', 'tennis racket': '网球拍',
        'bottle': '瓶子', 'wine glass': '酒杯', 'cup': '杯子', 'fork': '叉子',
        'knife': '刀', 'spoon': '勺子', 'bowl': '碗', 'banana': '香蕉',
        'apple': '苹果', 'sandwich': '三明治', 'orange': '橙子', 'broccoli': '西兰花',
        'carrot': '胡萝卜', 'hot dog': '热狗', 'pizza': '披萨', 'donut': '甜甜圈',
        'cake': '蛋糕', 'chair': '椅子', 'couch': '沙发', 'potted plant': '盆栽',
        'bed': '床', 'dining table': '餐桌', 'toilet': '马桶', 'tv': '电视',
        'laptop': '笔记本电脑', 'mouse': '鼠标', 'remote': '遥控器',
        'keyboard': '键盘', 'cell phone': '手机', 'microwave': '微波炉',
        'oven': '烤箱', 'toaster': '烤面包机', 'sink': '水槽',
        'refrigerator': '冰箱', 'book': '书', 'clock': '时钟', 'vase': '花瓶',
        'scissors': '剪刀', 'teddy bear': '泰迪熊', 'hair drier': '吹风机',
        'toothbrush': '牙刷'
    }
    
    def __init__(self, model_name='yolov8n.pt', confidence_threshold=0.5):
        """
        初始化物体检测器
        
        Args:
            model_name: YOLO模型名称
            confidence_threshold: 置信度阈值
        """
        self.model_name = model_name
        self.confidence_threshold = confidence_threshold
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """
        加载YOLO模型
        如果ultralytics库不可用，则使用模拟模式
        """
        try:
            from ultralytics import YOLO
            # 加载模型（会自动下载如果不存在）
            self.model = YOLO(self.model_name)
        except ImportError:
            print("警告: ultralytics库未安装，物体识别功能将使用模拟模式")
            self.model = None
        except Exception as e:
            print(f"警告: 加载YOLO模型失败: {e}，将使用模拟模式")
            self.model = None
    
    def detect(self, image_path, confidence_threshold=None):
        """
        对图像进行物体检测
        
        Args:
            image_path: 图像文件路径
            confidence_threshold: 置信度阈值（可选，覆盖默认值）
            
        Returns:
            dict: 检测结果，包含：
                - success: 是否成功
                - objects: 检测到的物体列表
                - count: 检测到的物体数量
                - max_confidence: 最高置信度
        """
        threshold = confidence_threshold or self.confidence_threshold
        
        if self.model is not None:
            return self._detect_with_yolo(image_path, threshold)
        else:
            return self._detect_simulated(image_path, threshold)
    
    def _detect_with_yolo(self, image_path, threshold):
        """
        使用YOLO模型进行实际检测
        
        Args:
            image_path: 图像文件路径
            threshold: 置信度阈值
            
        Returns:
            dict: 检测结果
        """
        try:
            # 运行推理
            results = self.model(image_path, conf=threshold)
            
            detected_objects = []
            max_confidence = 0.0
            
            for result in results:
                boxes = result.boxes
                
                for i, box in enumerate(boxes):
                    # 获取边界框坐标
                    x1, y1, x2, y2 = box.xyxy[0].tolist()
                    
                    # 获取置信度和类别
                    confidence = float(box.conf[0])
                    class_id = int(box.cls[0])
                    class_name = self.COCO_CLASSES[class_id] if class_id < len(self.COCO_CLASSES) else f'unknown_{class_id}'
                    
                    # 获取中文标签
                    chinese_label = self.CHINESE_LABELS.get(class_name, class_name)
                    
                    detected_objects.append({
                        'id': i,
                        'label': class_name,
                        'label_cn': chinese_label,
                        'confidence': round(confidence, 4),
                        'bounding_box': {
                            'x1': int(x1),
                            'y1': int(y1),
                            'x2': int(x2),
                            'y2': int(y2),
                            'width': int(x2 - x1),
                            'height': int(y2 - y1)
                        }
                    })
                    
                    if confidence > max_confidence:
                        max_confidence = confidence
            
            return {
                'success': True,
                'objects': detected_objects,
                'count': len(detected_objects),
                'max_confidence': round(max_confidence, 4),
                'model_used': self.model_name
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'objects': [],
                'count': 0,
                'max_confidence': 0.0
            }
    
    def _detect_simulated(self, image_path, threshold):
        """
        模拟物体检测（当实际模型不可用时使用）
        
        Args:
            image_path: 图像文件路径
            threshold: 置信度阈值
            
        Returns:
            dict: 模拟的检测结果
        """
        try:
            # 打开图像获取尺寸
            img = Image.open(image_path)
            width, height = img.size
            
            # 模拟检测一些物体
            simulated_objects = []
            
            # 根据图像特征模拟一些检测结果
            import random
            random.seed(hash(image_path) % 1000)
            
            # 随机生成1-5个物体
            num_objects = random.randint(1, 5)
            
            for i in range(num_objects):
                # 随机选择类别
                class_id = random.randint(0, len(self.COCO_CLASSES) - 1)
                class_name = self.COCO_CLASSES[class_id]
                
                # 随机生成边界框
                x1 = random.randint(0, width // 2)
                y1 = random.randint(0, height // 2)
                x2 = random.randint(width // 2, width)
                y2 = random.randint(height // 2, height)
                
                # 随机置信度（高于阈值）
                confidence = random.uniform(threshold, 1.0)
                
                chinese_label = self.CHINESE_LABELS.get(class_name, class_name)
                
                simulated_objects.append({
                    'id': i,
                    'label': class_name,
                    'label_cn': chinese_label,
                    'confidence': round(confidence, 4),
                    'bounding_box': {
                        'x1': x1,
                        'y1': y1,
                        'x2': x2,
                        'y2': y2,
                        'width': x2 - x1,
                        'height': y2 - y1
                    }
                })
            
            max_confidence = max([obj['confidence'] for obj in simulated_objects]) if simulated_objects else 0.0
            
            return {
                'success': True,
                'objects': simulated_objects,
                'count': len(simulated_objects),
                'max_confidence': round(max_confidence, 4),
                'model_used': 'simulated',
                'note': '使用模拟模式（ultralytics库未安装）'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'objects': [],
                'count': 0,
                'max_confidence': 0.0
            }
    
    def get_labels(self):
        """
        获取所有支持的标签
        
        Returns:
            dict: 包含英文和中文标签的字典
        """
        return {
            'english': self.COCO_CLASSES,
            'chinese': self.CHINESE_LABELS
        }


# 创建全局物体检测器实例
object_detector = ObjectDetector()


def detect_objects(image_path, confidence_threshold=0.5):
    """
    便捷函数：检测图像中的物体
    
    Args:
        image_path: 图像文件路径
        confidence_threshold: 置信度阈值
        
    Returns:
        dict: 检测结果
    """
    return object_detector.detect(image_path, confidence_threshold)
