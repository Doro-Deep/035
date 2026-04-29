"""
图像识别与特征提取系统 - 服务模块
包含所有图像处理相关的服务：
- 物体识别
- 人脸检测
- 特征提取
- 相似度对比
- 图像预处理
- 图像标注
"""
from app.services.object_detection import ObjectDetector, object_detector, detect_objects
from app.services.face_detection import FaceDetector, face_detector, detect_faces, compare_faces
from app.services.feature_extraction import FeatureExtractor, SimilarityComparer, feature_extractor, similarity_comparer, extract_image_features, compare_image_similarity
from app.services.image_processing import ImagePreprocessor, image_preprocessor, preprocess_image
from app.services.image_annotation import ImageAnnotator, image_annotator, annotate_image

__all__ = [
    # 物体识别
    'ObjectDetector',
    'object_detector',
    'detect_objects',
    
    # 人脸检测
    'FaceDetector',
    'face_detector',
    'detect_faces',
    'compare_faces',
    
    # 特征提取和相似度对比
    'FeatureExtractor',
    'SimilarityComparer',
    'feature_extractor',
    'similarity_comparer',
    'extract_image_features',
    'compare_image_similarity',
    
    # 图像预处理
    'ImagePreprocessor',
    'image_preprocessor',
    'preprocess_image',
    
    # 图像标注
    'ImageAnnotator',
    'image_annotator',
    'annotate_image'
]
