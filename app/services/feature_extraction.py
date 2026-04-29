"""
图像识别与特征提取系统 - 特征提取与相似度对比服务
实现图像特征提取和相似度计算功能
"""
import os
import cv2
import numpy as np
from PIL import Image
import json


class FeatureExtractor:
    """
    图像特征提取器
    支持多种特征提取方法：
    1. 颜色直方图特征
    2. 纹理特征（LBP）
    3. 形状特征（边缘检测）
    4. 深度学习特征（可选，需要额外库）
    """
    
    def __init__(self):
        """初始化特征提取器"""
        pass
    
    def extract_features(self, image_path, feature_types=None):
        """
        提取图像特征
        
        Args:
            image_path: 图像文件路径
            feature_types: 要提取的特征类型列表，默认为全部
                可选: ['color_histogram', 'texture_lbp', 'edge', 'deep']
                
        Returns:
            dict: 提取的特征字典
        """
        if feature_types is None:
            feature_types = ['color_histogram', 'texture_lbp', 'edge']
        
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
                    'error': '无法读取图像文件',
                    'features': {}
                }
            
            features = {}
            
            # 提取颜色直方图特征
            if 'color_histogram' in feature_types:
                color_features = self._extract_color_histogram(img)
                features['color_histogram'] = color_features
            
            # 提取LBP纹理特征
            if 'texture_lbp' in feature_types:
                texture_features = self._extract_lbp_features(img)
                features['texture_lbp'] = texture_features
            
            # 提取边缘特征
            if 'edge' in feature_types:
                edge_features = self._extract_edge_features(img)
                features['edge'] = edge_features
            
            # 计算综合特征向量
            combined_vector = self._combine_features(features)
            
            return {
                'success': True,
                'features': features,
                'combined_vector': combined_vector.tolist() if combined_vector is not None else None,
                'vector_length': len(combined_vector) if combined_vector is not None else 0,
                'image_info': {
                    'width': img.shape[1],
                    'height': img.shape[0],
                    'channels': img.shape[2] if len(img.shape) > 2 else 1
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'features': {}
            }
    
    def _extract_color_histogram(self, img, bins=64):
        """
        提取颜色直方图特征
        
        Args:
            img: 图像数组（BGR格式）
            bins: 直方图分箱数
            
        Returns:
            dict: 颜色直方图特征
        """
        # 转换为HSV色彩空间（更适合颜色描述）
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        
        # 计算各通道的直方图
        hist_h = cv2.calcHist([hsv], [0], None, [bins], [0, 180]).flatten()
        hist_s = cv2.calcHist([hsv], [1], None, [bins], [0, 256]).flatten()
        hist_v = cv2.calcHist([hsv], [2], None, [bins], [0, 256]).flatten()
        
        # 归一化
        hist_h = hist_h / (hist_h.sum() + 1e-10)
        hist_s = hist_s / (hist_s.sum() + 1e-10)
        hist_v = hist_v / (hist_v.sum() + 1e-10)
        
        # 计算RGB直方图
        hist_b = cv2.calcHist([img], [0], None, [bins], [0, 256]).flatten()
        hist_g = cv2.calcHist([img], [1], None, [bins], [0, 256]).flatten()
        hist_r = cv2.calcHist([img], [2], None, [bins], [0, 256]).flatten()
        
        hist_b = hist_b / (hist_b.sum() + 1e-10)
        hist_g = hist_g / (hist_g.sum() + 1e-10)
        hist_r = hist_r / (hist_r.sum() + 1e-10)
        
        # 计算颜色统计特征
        mean_bgr = cv2.mean(img)[:3]
        std_bgr = cv2.meanStdDev(img)[1].flatten()
        
        return {
            'hsv_histogram': {
                'hue': hist_h.tolist(),
                'saturation': hist_s.tolist(),
                'value': hist_v.tolist()
            },
            'rgb_histogram': {
                'red': hist_r.tolist(),
                'green': hist_g.tolist(),
                'blue': hist_b.tolist()
            },
            'color_stats': {
                'mean_bgr': list(mean_bgr),
                'std_bgr': list(std_bgr)
            },
            'bins': bins
        }
    
    def _extract_lbp_features(self, img, radius=1, n_points=8, bins=256):
        """
        提取LBP（局部二值模式）纹理特征
        
        Args:
            img: 图像数组
            radius: LBP半径
            n_points: LBP采样点数
            bins: 直方图分箱数
            
        Returns:
            dict: LBP纹理特征
        """
        try:
            # 转换为灰度图
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # 简单的LBP实现
            def simple_lbp(image):
                """简单的3x3 LBP实现"""
                rows, cols = image.shape
                lbp = np.zeros((rows - 2, cols - 2), dtype=np.uint8)
                
                for i in range(1, rows - 1):
                    for j in range(1, cols - 1):
                        center = image[i, j]
                        code = 0
                        # 比较8邻域
                        code |= (image[i-1, j-1] >= center) << 0
                        code |= (image[i-1, j] >= center) << 1
                        code |= (image[i-1, j+1] >= center) << 2
                        code |= (image[i, j+1] >= center) << 3
                        code |= (image[i+1, j+1] >= center) << 4
                        code |= (image[i+1, j] >= center) << 5
                        code |= (image[i+1, j-1] >= center) << 6
                        code |= (image[i, j-1] >= center) << 7
                        lbp[i-1, j-1] = code
                return lbp
            
            lbp_image = simple_lbp(gray)
            
            # 计算LBP直方图
            hist, _ = np.histogram(lbp_image.ravel(), bins=bins, range=(0, bins))
            
            # 归一化
            hist = hist / (hist.sum() + 1e-10)
            
            # 计算纹理统计特征
            mean_lbp = np.mean(lbp_image)
            std_lbp = np.std(lbp_image)
            energy = np.sum(hist ** 2)
            entropy = -np.sum(hist * np.log2(hist + 1e-10))
            
            return {
                'lbp_histogram': hist.tolist(),
                'texture_stats': {
                    'mean': float(mean_lbp),
                    'std': float(std_lbp),
                    'energy': float(energy),
                    'entropy': float(entropy)
                },
                'radius': radius,
                'n_points': n_points
            }
            
        except Exception as e:
            return {
                'error': str(e),
                'lbp_histogram': [],
                'texture_stats': {}
            }
    
    def _extract_edge_features(self, img, bins=64):
        """
        提取边缘特征
        
        Args:
            img: 图像数组
            bins: 直方图分箱数
            
        Returns:
            dict: 边缘特征
        """
        # 转换为灰度图
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # 使用Canny边缘检测
        edges = cv2.Canny(gray, 50, 150)
        
        # 计算边缘密度
        edge_density = np.sum(edges > 0) / edges.size
        
        # 计算方向直方图（使用Sobel）
        sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        
        # 计算梯度方向和幅度
        magnitude = np.sqrt(sobelx**2 + sobely**2)
        angle = np.arctan2(sobely, sobelx) * 180 / np.pi
        angle[angle < 0] += 180
        
        # 计算方向直方图
        hist, _ = np.histogram(angle.ravel(), bins=bins, range=(0, 180), 
                                weights=magnitude.ravel())
        hist = hist / (hist.sum() + 1e-10)
        
        # 计算梯度统计特征
        mean_magnitude = np.mean(magnitude)
        std_magnitude = np.std(magnitude)
        
        return {
            'edge_density': float(edge_density),
            'orientation_histogram': hist.tolist(),
            'gradient_stats': {
                'mean_magnitude': float(mean_magnitude),
                'std_magnitude': float(std_magnitude)
            },
            'canny_threshold_low': 50,
            'canny_threshold_high': 150
        }
    
    def _combine_features(self, features_dict):
        """
        将多种特征组合成一个综合特征向量
        
        Args:
            features_dict: 特征字典
            
        Returns:
            numpy.ndarray: 综合特征向量
        """
        vectors = []
        
        # 颜色直方图特征
        if 'color_histogram' in features_dict:
            color = features_dict['color_histogram']
            if 'hsv_histogram' in color:
                vectors.extend(color['hsv_histogram']['hue'])
                vectors.extend(color['hsv_histogram']['saturation'])
                vectors.extend(color['hsv_histogram']['value'])
            if 'color_stats' in color:
                vectors.extend(color['color_stats']['mean_bgr'])
                vectors.extend(color['color_stats']['std_bgr'])
        
        # LBP纹理特征
        if 'texture_lbp' in features_dict:
            texture = features_dict['texture_lbp']
            if 'lbp_histogram' in texture and texture['lbp_histogram']:
                vectors.extend(texture['lbp_histogram'])
            if 'texture_stats' in texture:
                stats = texture['texture_stats']
                vectors.append(stats.get('mean', 0))
                vectors.append(stats.get('std', 0))
                vectors.append(stats.get('energy', 0))
                vectors.append(stats.get('entropy', 0))
        
        # 边缘特征
        if 'edge' in features_dict:
            edge = features_dict['edge']
            vectors.append(edge.get('edge_density', 0))
            if 'orientation_histogram' in edge:
                vectors.extend(edge['orientation_histogram'])
            if 'gradient_stats' in edge:
                stats = edge['gradient_stats']
                vectors.append(stats.get('mean_magnitude', 0))
                vectors.append(stats.get('std_magnitude', 0))
        
        if not vectors:
            return None
        
        # 转换为numpy数组并归一化
        vector = np.array(vectors, dtype=np.float32)
        
        # L2归一化
        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm
        
        return vector


class SimilarityComparer:
    """
    图像相似度对比器
    支持多种相似度计算方法：
    1. 余弦相似度
    2. 欧氏距离
    3. 直方图交集
    4. 皮尔逊相关系数
    """
    
    def __init__(self):
        """初始化相似度对比器"""
        self.feature_extractor = FeatureExtractor()
    
    def compare_images(self, image_path1, image_path2, method='cosine'):
        """
        对比两张图像的相似度
        
        Args:
            image_path1: 第一张图像路径
            image_path2: 第二张图像路径
            method: 相似度计算方法
                可选: 'cosine', 'euclidean', 'histogram_intersection', 'correlation'
                
        Returns:
            dict: 相似度对比结果
        """
        try:
            # 提取两张图像的特征
            result1 = self.feature_extractor.extract_features(image_path1)
            result2 = self.feature_extractor.extract_features(image_path2)
            
            if not result1['success']:
                return {
                    'success': False,
                    'error': f'无法提取第一张图像的特征: {result1.get("error", "未知错误")}'
                }
            
            if not result2['success']:
                return {
                    'success': False,
                    'error': f'无法提取第二张图像的特征: {result2.get("error", "未知错误")}'
                }
            
            vec1 = result1.get('combined_vector')
            vec2 = result2.get('combined_vector')
            
            if vec1 is None or vec2 is None:
                return {
                    'success': False,
                    'error': '无法获取特征向量'
                }
            
            vec1 = np.array(vec1)
            vec2 = np.array(vec2)
            
            # 计算相似度
            similarity_result = self._calculate_similarity(vec1, vec2, method)
            
            # 计算多种相似度指标
            all_metrics = {
                'cosine': self._cosine_similarity(vec1, vec2),
                'euclidean': self._euclidean_similarity(vec1, vec2),
                'histogram_intersection': self._histogram_intersection(vec1, vec2),
                'correlation': self._pearson_correlation(vec1, vec2)
            }
            
            return {
                'success': True,
                'similarity': similarity_result,
                'method': method,
                'all_metrics': all_metrics,
                'image1_info': result1.get('image_info', {}),
                'image2_info': result2.get('image_info', {}),
                'threshold': 0.7,  # 默认相似度阈值
                'is_similar': similarity_result >= 0.7
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def compare_features(self, features1, features2, method='cosine'):
        """
        对比两个特征向量的相似度
        
        Args:
            features1: 第一个特征向量
            features2: 第二个特征向量
            method: 相似度计算方法
            
        Returns:
            dict: 相似度对比结果
        """
        try:
            vec1 = np.array(features1) if not isinstance(features1, np.ndarray) else features1
            vec2 = np.array(features2) if not isinstance(features2, np.ndarray) else features2
            
            similarity_result = self._calculate_similarity(vec1, vec2, method)
            
            return {
                'success': True,
                'similarity': similarity_result,
                'method': method
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def _calculate_similarity(self, vec1, vec2, method):
        """
        根据指定方法计算相似度
        
        Args:
            vec1: 第一个特征向量
            vec2: 第二个特征向量
            method: 计算方法
            
        Returns:
            float: 相似度值（0-1之间）
        """
        if method == 'cosine':
            return self._cosine_similarity(vec1, vec2)
        elif method == 'euclidean':
            return self._euclidean_similarity(vec1, vec2)
        elif method == 'histogram_intersection':
            return self._histogram_intersection(vec1, vec2)
        elif method == 'correlation':
            return self._pearson_correlation(vec1, vec2)
        else:
            # 默认使用余弦相似度
            return self._cosine_similarity(vec1, vec2)
    
    def _cosine_similarity(self, vec1, vec2):
        """
        计算余弦相似度
        
        Args:
            vec1: 第一个向量
            vec2: 第二个向量
            
        Returns:
            float: 余弦相似度（0-1之间）
        """
        try:
            dot_product = np.dot(vec1, vec2)
            norm1 = np.linalg.norm(vec1)
            norm2 = np.linalg.norm(vec2)
            
            if norm1 == 0 or norm2 == 0:
                return 0.0
            
            similarity = dot_product / (norm1 * norm2)
            
            # 确保在0-1范围内
            return max(0.0, min(1.0, similarity))
            
        except Exception:
            return 0.0
    
    def _euclidean_similarity(self, vec1, vec2):
        """
        计算欧氏距离相似度
        
        Args:
            vec1: 第一个向量
            vec2: 第二个向量
            
        Returns:
            float: 基于欧氏距离的相似度（0-1之间）
        """
        try:
            distance = np.linalg.norm(vec1 - vec2)
            
            # 将距离转换为相似度（距离越大，相似度越小）
            similarity = 1.0 / (1.0 + distance)
            
            return max(0.0, min(1.0, similarity))
            
        except Exception:
            return 0.0
    
    def _histogram_intersection(self, vec1, vec2):
        """
        计算直方图交集
        
        Args:
            vec1: 第一个直方图向量
            vec2: 第二个直方图向量
            
        Returns:
            float: 直方图交集（0-1之间）
        """
        try:
            # 取两个向量的最小值之和
            intersection = np.sum(np.minimum(vec1, vec2))
            
            # 归一化
            total = np.sum(vec1)
            if total == 0:
                return 0.0
            
            similarity = intersection / total
            
            return max(0.0, min(1.0, similarity))
            
        except Exception:
            return 0.0
    
    def _pearson_correlation(self, vec1, vec2):
        """
        计算皮尔逊相关系数
        
        Args:
            vec1: 第一个向量
            vec2: 第二个向量
            
        Returns:
            float: 相关系数（转换为0-1之间）
        """
        try:
            if len(vec1) != len(vec2):
                return 0.0
            
            # 计算均值
            mean1 = np.mean(vec1)
            mean2 = np.mean(vec2)
            
            # 计算协方差和标准差
            covariance = np.sum((vec1 - mean1) * (vec2 - mean2))
            std1 = np.sqrt(np.sum((vec1 - mean1) ** 2))
            std2 = np.sqrt(np.sum((vec2 - mean2) ** 2))
            
            if std1 == 0 or std2 == 0:
                return 0.0
            
            correlation = covariance / (std1 * std2)
            
            # 将-1到1的范围转换为0到1
            similarity = (correlation + 1) / 2
            
            return max(0.0, min(1.0, similarity))
            
        except Exception:
            return 0.0
    
    def find_similar_images(self, query_image_path, image_database, top_k=5, method='cosine'):
        """
        在图像数据库中查找相似图像
        
        Args:
            query_image_path: 查询图像路径
            image_database: 图像数据库，格式为 [{path: '', features: []}, ...]
            top_k: 返回前k个最相似的图像
            method: 相似度计算方法
            
        Returns:
            dict: 相似图像搜索结果
        """
        try:
            # 提取查询图像的特征
            query_result = self.feature_extractor.extract_features(query_image_path)
            
            if not query_result['success']:
                return {
                    'success': False,
                    'error': f'无法提取查询图像的特征: {query_result.get("error", "未知错误")}'
                }
            
            query_vector = query_result.get('combined_vector')
            if query_vector is None:
                return {
                    'success': False,
                    'error': '无法获取查询图像的特征向量'
                }
            
            query_vector = np.array(query_vector)
            
            # 计算与数据库中每张图像的相似度
            similarities = []
            
            for idx, db_item in enumerate(image_database):
                db_path = db_item.get('path', '')
                db_features = db_item.get('features', [])
                
                if db_features:
                    db_vector = np.array(db_features)
                    similarity = self._calculate_similarity(query_vector, db_vector, method)
                    
                    similarities.append({
                        'index': idx,
                        'path': db_path,
                        'similarity': similarity,
                        'rank': 0  # 将在排序后设置
                    })
            
            # 按相似度降序排序
            similarities.sort(key=lambda x: x['similarity'], reverse=True)
            
            # 设置排名
            for rank, item in enumerate(similarities):
                item['rank'] = rank + 1
            
            # 取前k个
            top_similar = similarities[:top_k]
            
            return {
                'success': True,
                'query_image': query_image_path,
                'total_images': len(image_database),
                'top_k': top_k,
                'method': method,
                'similar_images': top_similar,
                'threshold': 0.7
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }


# 创建全局实例
feature_extractor = FeatureExtractor()
similarity_comparer = SimilarityComparer()


def extract_image_features(image_path, feature_types=None):
    """
    便捷函数：提取图像特征
    
    Args:
        image_path: 图像文件路径
        feature_types: 特征类型列表
        
    Returns:
        dict: 特征提取结果
    """
    return feature_extractor.extract_features(image_path, feature_types)


def compare_image_similarity(image_path1, image_path2, method='cosine'):
    """
    便捷函数：对比两张图像的相似度
    
    Args:
        image_path1: 第一张图像路径
        image_path2: 第二张图像路径
        method: 相似度计算方法
        
    Returns:
        dict: 相似度对比结果
    """
    return similarity_comparer.compare_images(image_path1, image_path2, method)
