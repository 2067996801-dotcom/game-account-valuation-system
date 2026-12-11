
import pandas as pd
import numpy as np
import re


class FeatureExtractor:
    """从标题文本中提取特征的类"""
    
    def __init__(self):
        self.label_encoders = {}
    
    def extract_from_title(self, title):
        """从标题中提取所有特征"""
        if pd.isna(title):
            title = ""
        
        features = {}
        
        # 1. 贵族等级 (V0-V10)
        vip_match = re.search(r'V(\d+)', str(title))
        features['vip_level_from_title'] = int(vip_match.group(1)) if vip_match else 0
        
        # 2. 段位信息（包括详细段位如永恒钻石III, 永恒钻石V等）
        rank_keywords = ['倔强青铜', '秩序白银', '荣耀黄金', '尊贵铂金', '永恒钻石', 
                        '至尊星耀', '最强王者', '无双王者', '荣耀王者', '非凡王者',
                        '至圣王者', '传奇王者', '暂无段位']
        features['rank_from_title'] = 0
        for i, rank in enumerate(rank_keywords, 1):
            if rank in str(title):
                features['rank_from_title'] = i
                break
        
        # 2.1 段位详细等级（如III, V, I等）
        rank_detail_match = re.search(r'(永恒钻石|至尊星耀|尊贵铂金)([IVX]+)', str(title))
        if rank_detail_match:
            rank_detail = rank_detail_match.group(2)
            # 简单映射：I=1, II=2, III=3, IV=4, V=5
            rank_detail_map = {'I': 1, 'II': 2, 'III': 3, 'IV': 4, 'V': 5}
            features['rank_detail_level'] = rank_detail_map.get(rank_detail, 0)
        else:
            features['rank_detail_level'] = 0
        
        # 3. 英雄数量
        hero_match = re.search(r'英雄数量\s*(\d+)', str(title))
        features['hero_count_from_title'] = int(hero_match.group(1)) if hero_match else 0
        
        # 4. 皮肤数量
        skin_match = re.search(r'皮肤数量\s*(\d+)', str(title))
        features['skin_count_from_title'] = int(skin_match.group(1)) if skin_match else 0
        
        # 5. 荣耀典藏数量
        glory_match = re.search(r'荣耀典藏\s*(\d+)个', str(title))
        features['glory_count'] = int(glory_match.group(1)) if glory_match else 0
        
        # 6. 无双至尊数量
        wushuang_match = re.search(r'无双至尊\s*(\d+)个', str(title))
        features['wushuang_count'] = int(wushuang_match.group(1)) if wushuang_match else 0
        
        # 7. 传说皮肤数量
        legend_match = re.search(r'传说皮肤\s*(\d+)个', str(title))
        features['legend_skin_count'] = int(legend_match.group(1)) if legend_match else 0
        
        # 8. 星传说数量
        star_legend_match = re.search(r'星传说\s*(\d+)个', str(title))
        features['star_legend_count'] = int(star_legend_match.group(1)) if star_legend_match else 0
        
        # 9. 贵族积分
        vip_points = 0
        # 尝试多种格式
        vip_points_match = re.search(r'贵族积分[：:]\s*([\d.]+)w', str(title), re.IGNORECASE)
        if vip_points_match:
            vip_points = float(vip_points_match.group(1)) * 10000
        else:
            vip_points_match2 = re.search(r'贵族积分[：:]\s*([\d.]+)万', str(title))
            if vip_points_match2:
                vip_points = float(vip_points_match2.group(1)) * 10000
            else:
                vip_points_match3 = re.search(r'贵族积分[：:]\s*(\d+)', str(title))
                if vip_points_match3:
                    vip_points = float(vip_points_match3.group(1))
                else:
                    # 尝试不带冒号的格式
                    vip_points_match4 = re.search(r'贵族积分(\d+)', str(title))
                    if vip_points_match4:
                        vip_points = float(vip_points_match4.group(1))
        features['vip_points'] = vip_points
        
        # 10. 是否可二次实名
        features['can_second_auth'] = 1 if ('可二次' in str(title) or '有二次' in str(title)) else 0
        
        # 11. 是否无防沉迷
        features['no_anti_addiction'] = 1 if '无防沉迷' in str(title) else 0
        
        # 12. 荣耀水晶数量（已兑换）
        crystal_match = re.search(r'(\d+)水晶\(已兑换\)', str(title))
        features['crystal_exchanged'] = int(crystal_match.group(1)) if crystal_match else 0
        
        # 13. 未兑换水晶数量
        crystal_unexchanged_match = re.search(r'(\d+)水晶\(未兑换\)', str(title))
        features['crystal_unexchanged'] = int(crystal_unexchanged_match.group(1)) if crystal_unexchanged_match else 0
        
        # 14. 总水晶数量（包括已兑换和未兑换）
        # 先尝试提取总水晶数（不带括号的）
        crystal_total_match = re.search(r'(\d+)水(?!晶\(已兑换\)|晶\(未兑换\))', str(title))
        if crystal_total_match and features['crystal_exchanged'] == 0 and features['crystal_unexchanged'] == 0:
            # 检查是否在"已兑换"或"未兑换"之前
            match_pos = crystal_total_match.start()
            title_str = str(title)
            if '已兑换' not in title_str[max(0, match_pos-20):match_pos+20] and \
               '未兑换' not in title_str[max(0, match_pos-20):match_pos+20]:
                features['crystal_total'] = int(crystal_total_match.group(1))
            else:
                features['crystal_total'] = features['crystal_exchanged'] + features['crystal_unexchanged']
        else:
            features['crystal_total'] = features['crystal_exchanged'] + features['crystal_unexchanged']
        
        # 15. 段位信息（详细）- 提取段位数字（如"打野52段"、"对抗32段"等）
        rank_segment = 0
        # 提取各种段位信息
        segment_patterns = [
            r'打野(\d+)段', r'对抗(\d+)段', r'发育(\d+)段', r'中路(\d+)段', 
            r'游走(\d+)段', r'(\d+)段打野', r'(\d+)段对抗', r'(\d+)段发育',
            r'(\d+)段中路', r'(\d+)段游走'
        ]
        for pattern in segment_patterns:
            match = re.search(pattern, str(title))
            if match:
                rank_segment = max(rank_segment, int(match.group(1)))
        features['rank_segment'] = rank_segment
        
        # 16. 金标数量（多种格式）
        gold_badge_count = 0
        gold_badge_match = re.search(r'(\d+)金标', str(title))
        if gold_badge_match:
            gold_badge_count = int(gold_badge_match.group(1))
        else:
            # 尝试"X个金标"格式
            gold_badge_match2 = re.search(r'(\d+)个金标', str(title))
            if gold_badge_match2:
                gold_badge_count = int(gold_badge_match2.group(1))
        features['gold_badge_count'] = gold_badge_count
        
        # 17. 银标数量（多种格式）
        silver_badge_count = 0
        silver_badge_match = re.search(r'(\d+)银标', str(title))
        if silver_badge_match:
            silver_badge_count = int(silver_badge_match.group(1))
        else:
            # 尝试"X个银标"格式
            silver_badge_match2 = re.search(r'(\d+)个银标', str(title))
            if silver_badge_match2:
                silver_badge_count = int(silver_badge_match2.group(1))
        features['silver_badge_count'] = silver_badge_count
        
        # 18. 省标数量（多种格式）
        province_badge_count = 0
        province_badge_match = re.search(r'(\d+)省标', str(title))
        if province_badge_match:
            province_badge_count = int(province_badge_match.group(1))
        else:
            # 尝试"X个省标"格式
            province_badge_match2 = re.search(r'(\d+)个省标', str(title))
            if province_badge_match2:
                province_badge_count = int(province_badge_match2.group(1))
        features['province_badge_count'] = province_badge_count
        
        # 18.1 国服标数量
        guofu_match = re.search(r'(\d+)国服', str(title))
        features['guofu_badge_count'] = int(guofu_match.group(1)) if guofu_match else 0
        
        # 19. 印记数量
        mark_match = re.search(r'(\d+)印记', str(title))
        features['mark_count'] = int(mark_match.group(1)) if mark_match else 0
        
        # 20. 按键数量
        key_match = re.search(r'(\d+)按键', str(title))
        features['key_count'] = int(key_match.group(1)) if key_match else 0
        
        # 21. 天幕数量
        sky_match = re.search(r'(\d+)天幕', str(title))
        features['sky_count'] = int(sky_match.group(1)) if sky_match else 0
        
        # 22. 限定皮肤数量（估算）
        limited_match = re.search(r'(\d+)限定', str(title))
        features['limited_skin_count'] = int(limited_match.group(1)) if limited_match else 0
        
        # 23. 史诗皮肤数量（估算）
        epic_match = re.search(r'(\d+)史诗', str(title))
        features['epic_skin_count'] = int(epic_match.group(1)) if epic_match else 0
        
        # 24. 紫星币数量
        purple_star_match = re.search(r'(\d+)紫星币', str(title))
        features['purple_star_coins'] = int(purple_star_match.group(1)) if purple_star_match else 0
        
        # 25. 夺宝幸运值（多种格式）
        lucky_value = 0
        lucky_match = re.search(r'(\d+)夺宝', str(title))
        if lucky_match:
            lucky_value = int(lucky_match.group(1))
        else:
            # 尝试"夺宝幸运值XXX"格式
            lucky_match2 = re.search(r'夺宝幸运值[：:]?\s*(\d+)', str(title))
            if lucky_match2:
                lucky_value = int(lucky_match2.group(1))
        features['lucky_value'] = lucky_value
        
        # 25.1 提取"水"的数量（如"2水"表示2个水晶）
        water_match = re.search(r'(\d+)水(?!晶)', str(title))
        features['water_count'] = int(water_match.group(1)) if water_match else 0
        
        # 25.2 提取"无双"数量（如"0无双"）
        wushuang_short_match = re.search(r'(\d+)无双(?!至尊)', str(title))
        features['wushuang_short_count'] = int(wushuang_short_match.group(1)) if wushuang_short_match else 0
        
        # 25.3 内测皮肤数量
        neice_match = re.search(r'(\d+)内测', str(title))
        features['neice_skin_count'] = int(neice_match.group(1)) if neice_match else 0
        
        # 25.4 信用分
        credit_match = re.search(r'信用分[：:]?\s*(\d+)', str(title))
        features['credit_score'] = int(credit_match.group(1)) if credit_match else 0
        
        # 25.5 万战数量
        wanzhan_match = re.search(r'(\d+)万战', str(title))
        features['wanzhan_count'] = int(wanzhan_match.group(1)) if wanzhan_match else 0
        
        # 25.6 小国标数量
        xiaoguo_match = re.search(r'(\d+)小国', str(title))
        features['xiaoguo_badge_count'] = int(xiaoguo_match.group(1)) if xiaoguo_match else 0
        
        # 25.7 大国标数量
        daguo_match = re.search(r'(\d+)大国', str(title))
        features['daguo_badge_count'] = int(daguo_match.group(1)) if daguo_match else 0
        
        # 25.8 市标数量（多种格式）
        shi_badge_count = 0
        shi_match = re.search(r'(\d+)市标', str(title))
        if shi_match:
            shi_badge_count = int(shi_match.group(1))
        else:
            # 尝试"X个市标"格式
            shi_match2 = re.search(r'(\d+)个市标', str(title))
            if shi_match2:
                shi_badge_count = int(shi_match2.group(1))
        features['shi_badge_count'] = shi_badge_count
        
        # 25.9 是否满铭文
        features['has_full_mingwen'] = 1 if ('满铭文' in str(title) or '五级铭文' in str(title)) else 0
        
        # 25.10 是否包人脸
        features['has_baolian'] = 1 if '包人脸' in str(title) else 0
        
        # 25.11 是否可改**
        features['has_kegei'] = 1 if '可改**' in str(title) or '可改' in str(title) else 0
        
        # 26. 标题长度（作为文本丰富度的指标）
        features['title_length'] = len(str(title))
        
        # 27. 是否包含特定关键词
        keywords = ['典藏', '传说', '限定', '星元', '水晶', '金标', '银标', '省标', 
                   '满铭文', '女号', '男号', '营地', 'tt', 'xyw', 'zz', '荣耀水晶',
                   '荣耀典藏', '无双至尊', '星传说', '紫星币', '夺宝', '天幕', '按键',
                   '内测', '万战', '小国', '大国', '国服', '市标', '包人脸', '可改',
                   '连体', '一体号', '成品号', '急卖', '退游', '清仓', '特价']
        for keyword in keywords:
            features[f'has_{keyword}'] = 1 if keyword in str(title) else 0
        
        # 28. 提取皮肤数量（从标题中的"X皮"格式）
        skin_short_match = re.search(r'(\d+)皮(?!肤)', str(title))
        if skin_short_match and features['skin_count_from_title'] == 0:
            features['skin_count_from_title'] = int(skin_short_match.group(1))
        
        # 29. 提取传说数量（从标题中的"X传说"格式）
        legend_short_match = re.search(r'(\d+)传说(?!皮肤)', str(title))
        if legend_short_match and features['legend_skin_count'] == 0:
            features['legend_skin_count'] = int(legend_short_match.group(1))
        
        # 30. 提取典藏数量（从标题中的"X典藏"格式）
        glory_short_match = re.search(r'(\d+)典藏(?!：)', str(title))
        if glory_short_match and features['glory_count'] == 0:
            features['glory_count'] = int(glory_short_match.group(1))
        
        # 31. 提取星元数量（从标题中的"X星元"格式）
        xingyuan_match = re.search(r'(\d+)星元', str(title))
        if xingyuan_match:
            features['xingyuan_count'] = int(xingyuan_match.group(1))
        else:
            features['xingyuan_count'] = 0
        
        # 32. 提取英雄数量（从标题中的"X英雄"格式，如果之前没提取到）
        hero_short_match = re.search(r'(\d+)英雄(?!数量)', str(title))
        if hero_short_match and features['hero_count_from_title'] == 0:
            features['hero_count_from_title'] = int(hero_short_match.group(1))
        
        # 33. 提取皮肤数量（从标题中的"X皮肤"格式，如果之前没提取到）
        skin_full_match = re.search(r'(\d+)皮肤(?!数量)', str(title))
        if skin_full_match and features['skin_count_from_title'] == 0:
            features['skin_count_from_title'] = int(skin_full_match.group(1))
        
        # 34. 提取王者印记数量（从标题中的"X印记"或"X王者印记"格式）
        yinji_match = re.search(r'(\d+)王者印记', str(title))
        if yinji_match:
            features['wangzhe_yinji_count'] = int(yinji_match.group(1))
        else:
            features['wangzhe_yinji_count'] = 0
        
        # 35. 提取传说天幕数量
        tianmu_match = re.search(r'(\d+)传说天幕', str(title))
        features['legend_tianmu_count'] = int(tianmu_match.group(1)) if tianmu_match else 0
        
        # 36. 提取个性按键数量（如果之前没提取到）
        if features['key_count'] == 0:
            gexing_key_match = re.search(r'(\d+)个性按键', str(title))
            if gexing_key_match:
                features['key_count'] = int(gexing_key_match.group(1))
        
        # 37. 提取夺宝幸运值（如果之前没提取到）
        if features['lucky_value'] == 0:
            duobao_lucky_match = re.search(r'夺宝幸运值[：:]?\s*(\d+)', str(title))
            if duobao_lucky_match:
                features['lucky_value'] = int(duobao_lucky_match.group(1))
        
        # 38. 提取贵族积分（如果之前没提取到，尝试更多格式）
        if features['vip_points'] == 0:
            # 尝试"贵族积分***"格式（星号表示隐藏）
            vip_star_match = re.search(r'贵族积分\*+', str(title))
            if vip_star_match:
                features['vip_points_has_star'] = 1
            else:
                features['vip_points_has_star'] = 0
            
            # 尝试"X万贵族积分"格式
            vip_wan_match = re.search(r'([\d.]+)万贵族积分', str(title))
            if vip_wan_match:
                features['vip_points'] = float(vip_wan_match.group(1)) * 10000
        
        return features
    
    def extract_all_features(self, df):
        """提取所有特征"""
        print("开始提取特征...")
        
        # 从标题提取特征
        title_features = []
        for idx, title in enumerate(df['标题']):
            if (idx + 1) % 1000 == 0:
                print(f"已处理 {idx + 1}/{len(df)} 条记录")
            title_features.append(self.extract_from_title(title))
        
        title_df = pd.DataFrame(title_features)
        
        # 处理价格列（移除¥符号并转换为数值）- 仅当存在价格列时（训练时）
        # 注意：价格是目标变量，不是特征，预测时不需要
        if '价格' in df.columns:
            df['价格_数值'] = df['价格'].astype(str).str.replace('¥', '').str.replace(',', '').astype(float)
        
        # 处理其他结构化特征
        feature_df = pd.DataFrame()
        
        # 注意：系统版本、账号类型、服务区、服务器、发布时间不参与训练和预测
        # 这些字段已被移除
        
        # 段位编码（从结构化列）
        if '段位' in df.columns:
            rank_mapping = {
                '倔强青铜': 1, '秩序白银': 2, '荣耀黄金': 3, '尊贵铂金': 4,
                '永恒钻石': 5, '至尊星耀': 6, '最强王者': 7, '无双王者': 8,
                '荣耀王者': 9, '非凡王者': 10, '无': 0
            }
            feature_df['段位_编码'] = df['段位'].map(rank_mapping).fillna(0)
        
        # 二次实名编码
        if '二次实名' in df.columns:
            feature_df['二次实名_可'] = (df['二次实名'] == '可二次').astype(int)
            feature_df['二次实名_不可'] = (df['二次实名'] == '不可二次').astype(int)
        
        # 贵族等级编码（从结构化列，如果标题中没有则使用）
        if '贵族等级' in df.columns:
            vip_match = df['贵族等级'].astype(str).str.extract(r'V(\d+)')
            vip_structured = vip_match[0].fillna(0).astype(int)
            # 如果标题中没有提取到贵族等级，使用结构化数据
            title_df['贵族等级_最终'] = np.where(
                title_df['vip_level_from_title'] == 0,
                vip_structured.values,
                title_df['vip_level_from_title'].values
            )
        else:
            title_df['贵族等级_最终'] = title_df['vip_level_from_title']
        
        # 皮肤数量（从结构化列，如果标题中没有则使用）
        if '皮肤数量' in df.columns:
            skin_structured = pd.to_numeric(df['皮肤数量'], errors='coerce').fillna(0)
            # 如果标题中没有提取到皮肤数量，使用结构化数据
            title_df['皮肤数量_最终'] = np.where(
                title_df['skin_count_from_title'] == 0,
                skin_structured.values,
                title_df['skin_count_from_title'].values
            )
        else:
            title_df['皮肤数量_最终'] = title_df['skin_count_from_title']
        
        # 防沉迷限制编码
        if '防沉迷限制' in df.columns:
            feature_df['防沉迷_无'] = (df['防沉迷限制'] == '无防沉迷').astype(int)
        
        # 注意：发布时间特征已被移除，不参与训练和预测
        
        # 合并所有特征（标题特征优先）
        all_features = pd.concat([title_df, feature_df], axis=1)
        
        # 移除重复的特征列（保留标题提取的版本）
        # 如果标题中有提取到，就不需要结构化的重复特征
        if '皮肤数量_结构化' in all_features.columns and '皮肤数量_最终' in all_features.columns:
            all_features = all_features.drop('皮肤数量_结构化', axis=1)
        if '贵族等级_数值' in all_features.columns and '贵族等级_最终' in all_features.columns:
            all_features = all_features.drop('贵族等级_数值', axis=1)
        
        # 处理缺失值
        all_features = all_features.fillna(0)
        
        # 返回特征和价格（如果存在）
        # 注意：价格是目标变量，训练时需要，预测时不需要
        if '价格_数值' in df.columns:
            return all_features, df['价格_数值']
        else:
            # 预测时没有价格列，返回None作为占位符
            return all_features, None
