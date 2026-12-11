
import pandas as pd
import numpy as np
import joblib
import warnings
warnings.filterwarnings('ignore')

# 导入特征提取器（必须在加载pickle之前导入）
from feature_extractor import FeatureExtractor

# 为了向后兼容，如果pickle文件是在train_model模块中保存的
import sys
import types
if 'train_model' not in sys.modules:
    train_model_module = types.ModuleType('train_model')
    sys.modules['train_model'] = train_model_module
    train_model_module.FeatureExtractor = FeatureExtractor


def predict_price(title=None, rank=None, second_auth=None, vip_level=None, 
                  skin_count=None, anti_addiction=None):
    """
    预测游戏账号价格
    
    参数:
        title: 标题文本（必需）
        rank: 段位（可选）
        second_auth: 二次实名（可选）
        vip_level: 贵族等级（可选）
        skin_count: 皮肤数量（可选）
        anti_addiction: 防沉迷限制（可选）
        
    注意: 系统版本、账号类型、服务区、服务器、发布时间不参与预测
    
    返回:
        预测价格
    """
    # 加载模型和特征提取器
    try:
        model = joblib.load('xgb_model.pkl')
        extractor = joblib.load('feature_extractor.pkl')
        feature_columns = joblib.load('feature_columns.pkl')
    except FileNotFoundError:
        print("错误: 未找到模型文件，请先运行 train_model.py 训练模型")
        return None
    
    # 构建输入数据
    if title is None:
        print("错误: 标题是必需参数")
        return None
    
    # 创建DataFrame（单行）
    # 注意: 系统版本、账号类型、服务区、服务器、发布时间不参与预测，已移除
    input_data = pd.DataFrame({
        '标题': [title],
        '段位': [rank] if rank else [None],
        '二次实名': [second_auth] if second_auth else [None],
        '贵族等级': [vip_level] if vip_level else [None],
        '皮肤数量': [skin_count] if skin_count else [None],
        '防沉迷限制': [anti_addiction] if anti_addiction else [None]
    })
    
    # 提取特征
    X, _ = extractor.extract_all_features(input_data)
    
    # 确保特征列顺序与训练时一致
    X = X.reindex(columns=feature_columns, fill_value=0)
    
    # 预测
    price = model.predict(X)[0]
    
    # 统一转为 Python float，避免 numpy.float32 造成 JSON 序列化失败
    price_value = float(price)
    return max(0.0, price_value)  # 确保价格不为负


def predict_batch(csv_file=None, data=None):
    """
    批量预测
    
    参数:
        csv_file: CSV文件路径
        data: DataFrame对象（可选）
    
    返回:
        包含预测结果的DataFrame
    """
    # 加载模型
    try:
        model = joblib.load('xgb_model.pkl')
        extractor = joblib.load('feature_extractor.pkl')
        feature_columns = joblib.load('feature_columns.pkl')
    except FileNotFoundError:
        print("错误: 未找到模型文件，请先运行 train_model.py 训练模型")
        return None
    
    # 读取数据
    if data is None:
        if csv_file is None:
            print("错误: 请提供CSV文件路径或DataFrame对象")
            return None
        data = pd.read_csv(csv_file, encoding='utf-8')
    
    # 提取特征
    X, _ = extractor.extract_all_features(data)
    
    # 确保特征列顺序与训练时一致
    X = X.reindex(columns=feature_columns, fill_value=0)
    
    # 预测
    predictions = model.predict(X)
    predictions = np.maximum(predictions, 0)  # 确保价格不为负
    
    # 添加预测结果到数据
    result = data.copy()
    result['预测价格'] = predictions
    
    return result


if __name__ == '__main__':
    # 示例1: 单个预测
    print("=" * 50)
    print("游戏账号估价预测")
    print("=" * 50)
    
    # 示例标题
    example_title = "【贵族等级 V10 段位 倔强青铜 英雄数量 120 皮肤数量 308 荣耀典藏 1个 弑枪猎影 无双至尊 0个 传说皮肤 8个 炽阳神光,游龙清影,一念神魔,零号·赤焰,李逍遥,乞巧织情,无双飞将,逐花归海 星传说 0个】[***]tt营地号***-有二次-安卓qq-v7-贵族积分4.1w-308皮-1典藏：弑枪猎影-14传说"
    print("\n示例预测:")
    print(f"标题: {example_title[:100]}...")
    
    predicted_price = predict_price(
        title=example_title,
        rank="倔强青铜",
        second_auth="可二次",
        vip_level="V10",
        skin_count=308,
        anti_addiction="无防沉迷"
    )
    
    if predicted_price is not None:
        print(f"预测价格: ¥{predicted_price:.2f}")


