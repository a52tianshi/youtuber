"""
光线计算模块
处理 Snell 定律、折射、全反射等物理计算
"""
import numpy as np
from config import N_AIR, N_GLASS, EPSILON_SMALL, EPSILON_TINY, RAY_EXTEND_LENGTH


def calculate_refraction(incident_dir, normal_vec, n1, n2):
    """
    计算折射光线方向（使用 Snell 定律）
    
    Args:
        incident_dir: 入射光线方向（归一化向量）
        normal_vec: 法线方向（指向介质2内部，归一化向量）
        n1: 介质1的折射率
        n2: 介质2的折射率
    
    Returns:
        tuple: (refracted_dir, total_internal_reflection)
            - refracted_dir: 折射光线方向（归一化向量），如果全反射则为 None
            - total_internal_reflection: 是否发生全反射
    """
    # 计算入射角
    cos_incident = np.dot(incident_dir, -normal_vec)  # 法线反方向（指向外部）
    sin_incident = np.sqrt(max(0, 1 - cos_incident**2))
    
    # 根据折射定律：n1*sin(θ1) = n2*sin(θ2)
    sin_refracted = (n1 / n2) * sin_incident
    
    # 检查是否发生全反射
    if sin_refracted > 1:
        return None, True
    
    # 计算折射角
    cos_refracted = np.sqrt(max(0, 1 - sin_refracted**2))
    
    # 计算折射光线方向（使用向量形式 Snell 定律）
    incident_normal_component = np.dot(incident_dir, -normal_vec)
    incident_tangent = incident_dir - incident_normal_component * (-normal_vec)
    
    # 折射光线的切向分量（平行于界面）
    refracted_tangent = (n1 / n2) * incident_tangent
    # 折射光线的法向分量（垂直于界面，指向介质2内部）
    refracted_normal = -cos_refracted * normal_vec
    
    # 折射光线方向
    refracted_dir = refracted_tangent + refracted_normal
    refracted_length_dir = np.linalg.norm(refracted_dir)
    if refracted_length_dir > 0:
        refracted_dir = refracted_dir / refracted_length_dir  # 归一化
    
    return refracted_dir, False


def find_ray_intersection_with_line(ray_start, ray_dir, line_point, line_dir):
    """
    计算光线与直线的交点
    
    Args:
        ray_start: 光线起点
        ray_dir: 光线方向（归一化）
        line_point: 直线上一点
        line_dir: 直线方向（归一化）
    
    Returns:
        np.array or None: 交点坐标，如果无交点则返回 None
    """
    # 使用参数方程求解
    # 光线：P = ray_start + t * ray_dir
    # 直线：Q = line_point + s * line_dir
    
    # 计算叉积判断是否平行
    cross = np.cross(ray_dir[:2], line_dir[:2])
    if abs(cross) < EPSILON_SMALL:
        return None
    
    # 求解参数 t 和 s
    diff = line_point[:2] - ray_start[:2]
    t = np.cross(diff, line_dir[:2]) / cross
    
    if t < 0:
        return None
    
    intersection = ray_start + t * ray_dir
    return intersection


def find_ray_intersection_with_vertical_line(ray_start, ray_dir, x_value, y_min, y_max):
    """
    计算光线与垂直线的交点
    
    Args:
        ray_start: 光线起点
        ray_dir: 光线方向（归一化）
        x_value: 垂直线的 x 坐标
        y_min: y 坐标最小值
        y_max: y 坐标最大值
    
    Returns:
        np.array or None: 交点坐标，如果无交点或不在范围内则返回 None
    """
    if abs(ray_dir[0]) < EPSILON_SMALL:
        # 光线几乎垂直，延伸到垂直线
        intersection = np.array([x_value, ray_start[1] + ray_dir[1] * RAY_EXTEND_LENGTH, 0])
        intersection[1] = np.clip(intersection[1], y_min, y_max)
        if y_min <= intersection[1] <= y_max:
            return intersection
        return None
    
    # 计算参数 t
    t = (x_value - ray_start[0]) / ray_dir[0]
    if t < 0:
        return None
    
    intersection = ray_start + t * ray_dir
    intersection[0] = x_value  # 确保在垂直线上
    
    # 检查 y 坐标是否在范围内
    if y_min <= intersection[1] <= y_max:
        return intersection
    
    # 如果不在范围内，检查是否接近端点
    if abs(intersection[0] - x_value) < EPSILON_SMALL:
        if intersection[1] < y_min:
            return np.array([x_value, y_min, 0])
        elif intersection[1] > y_max:
            return np.array([x_value, y_max, 0])
    
    return None
