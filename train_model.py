

import pandas as pd
import numpy as np
import re
from sklearn.model_selection import train_test_split, cross_val_score, KFold
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score, make_scorer
import xgboost as xgb
import joblib
import warnings
warnings.filterwarnings('ignore')

# 导入特征提取器
from feature_extractor import FeatureExtractor

# 为了向后兼容，如果pickle文件是在train_model模块中保存的，需要这样处理
import sys
import types
# 确保FeatureExtractor类可以被pickle正确加载
if 'train_model' not in sys.modules:
    train_model_module = types.ModuleType('train_model')
    sys.modules['train_model'] = train_model_module
    train_model_module.FeatureExtractor = FeatureExtractor

# FeatureExtractor类已移动到feature_extractor.py模块
# 现在可以直接导入使用


def train_model():
    """训练XGBoost模型"""
    print("=" * 50)
    print("游戏账号估价模型训练")
    print("=" * 50)
    
    # 读取数据
    print("\n1. 读取数据...")
    df = pd.read_csv('data.csv', encoding='utf-8')
    print(f"数据形状: {df.shape}")
    print(f"列名: {df.columns.tolist()}")
    
    # 提取特征
    extractor = FeatureExtractor()
    X, y = extractor.extract_all_features(df)
    
    print(f"\n提取的特征数量: {X.shape[1]}")
    print(f"特征列名: {X.columns.tolist()}")
    
    # 移除异常值（价格过高或过低）
    print("\n2. 数据清洗...")
    price_q1 = y.quantile(0.01)
    price_q99 = y.quantile(0.99)
    mask = (y >= price_q1) & (y <= price_q99)
    X = X[mask]
    y = y[mask]
    print(f"清洗后数据量: {len(X)}")
    print(f"价格范围: ¥{y.min():.2f} - ¥{y.max():.2f}")
    
    # 特征选择：移除重要性为0的特征（减少过拟合风险）
    print("\n2.1 特征选择...")
    # 先训练一个简单的模型来评估特征重要性
    temp_model = xgb.XGBRegressor(n_estimators=50, max_depth=3, random_state=42, n_jobs=-1)
    temp_model.fit(X, y)
    feature_importance_temp = pd.Series(temp_model.feature_importances_, index=X.columns)
    # 保留重要性大于0的特征
    important_features = feature_importance_temp[feature_importance_temp > 0].index
    X = X[important_features]
    print(f"特征选择后: {X.shape[1]} 个特征 (移除了 {len(feature_importance_temp) - len(important_features)} 个无用特征)")
    
    # 划分训练集和测试集
    print("\n3. 划分数据集...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    print(f"训练集大小: {X_train.shape}")
    print(f"测试集大小: {X_test.shape}")
    
    # 训练XGBoost模型（优化参数以减少过拟合）
    print("\n4. 训练XGBoost模型...")
    model = xgb.XGBRegressor(
        n_estimators=1000,  # 增加树的数量，配合更小的学习率
        max_depth=5,  # 降低树深度，减少模型复杂度
        learning_rate=0.03,  # 降低学习率，使模型更稳定
        subsample=0.7,  # 降低采样比例，增加随机性
        colsample_bytree=0.7,  # 降低特征采样比例
        min_child_weight=3,  # 增加叶子节点最小权重，防止过拟合
        gamma=0.1,  # 增加最小损失减少量，防止过拟合
        reg_alpha=0.1,  # L1正则化
        reg_lambda=1.0,  # L2正则化
        random_state=42,
        n_jobs=-1,
        tree_method='hist'
    )
    
    # 使用兼容不同版本XGBoost的API（增加早停轮数以减少过拟合）
    try:
        # 尝试使用新版本的callbacks API (XGBoost 2.0+)
        from xgboost import callback
        model.fit(
            X_train, y_train,
            eval_set=[(X_test, y_test)],
            callbacks=[callback.EarlyStopping(rounds=100, save_best=True)],  # 增加早停轮数
            verbose=100
        )
    except (AttributeError, TypeError, ImportError):
        # 如果新版本API不可用，尝试旧版本 (XGBoost < 2.0)
        try:
            model.fit(
                X_train, y_train,
                eval_set=[(X_test, y_test)],
                early_stopping_rounds=100,  # 增加早停轮数
                verbose=100
            )
        except TypeError:
            # 如果都不支持，就不使用早停
            print("警告: 当前XGBoost版本不支持早停，将训练完整模型")
            model.fit(
                X_train, y_train,
                eval_set=[(X_test, y_test)],
                verbose=100
            )
    
    # 预测
    print("\n5. 模型评估...")
    y_train_pred = model.predict(X_train)
    y_test_pred = model.predict(X_test)
    
    # 计算指标
    train_rmse = np.sqrt(mean_squared_error(y_train, y_train_pred))
    test_rmse = np.sqrt(mean_squared_error(y_test, y_test_pred))
    train_mae = mean_absolute_error(y_train, y_train_pred)
    test_mae = mean_absolute_error(y_test, y_test_pred)
    train_r2 = r2_score(y_train, y_train_pred)
    test_r2 = r2_score(y_test, y_test_pred)
    
    print(f"\n训练集指标:")
    print(f"  RMSE: {train_rmse:.2f}")
    print(f"  MAE: {train_mae:.2f}")
    print(f"  R²: {train_r2:.4f}")
    
    print(f"\n测试集指标:")
    print(f"  RMSE: {test_rmse:.2f}")
    print(f"  MAE: {test_mae:.2f}")
    print(f"  R²: {test_r2:.4f}")
    
    # 过拟合检查
    print(f"\n过拟合分析:")
    rmse_gap = train_rmse - test_rmse
    mae_gap = train_mae - test_mae
    r2_gap = train_r2 - test_r2
    print(f"  RMSE差距: {rmse_gap:.2f} (负值表示过拟合)")
    print(f"  MAE差距: {mae_gap:.2f} (负值表示过拟合)")
    print(f"  R²差距: {r2_gap:.4f} (正值表示过拟合)")
    
    if train_rmse < test_rmse * 0.8 or train_r2 > test_r2 + 0.1:
        print("  ⚠️  警告: 检测到过拟合，建议进一步调整参数")
    else:
        print("  ✓ 模型泛化能力良好")
    
    # 特征重要性
    print("\n6. 特征重要性 (Top 20):")
    feature_importance = pd.DataFrame({
        'feature': X.columns,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    print(feature_importance.head(20).to_string(index=False))
    
    # 保存模型和特征提取器
    print("\n7. 保存模型...")
    joblib.dump(model, 'xgb_model.pkl')
    joblib.dump(extractor, 'feature_extractor.pkl')
    joblib.dump(X.columns.tolist(), 'feature_columns.pkl')
    print("模型已保存到: xgb_model.pkl")
    print("特征提取器已保存到: feature_extractor.pkl")
    print("特征列名已保存到: feature_columns.pkl")
    
    print("\n训练完成！")
    return model, extractor


if __name__ == '__main__':
    train_model()
