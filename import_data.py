
import pandas as pd
import re
from datetime import datetime
from app import app
from models import db, User, GameAccount

def parse_price(price_str):
    """解析价格字符串，去掉¥符号和逗号"""
    if pd.isna(price_str):
        return 0.0
    # 去掉¥符号和逗号
    price_str = str(price_str).replace('¥', '').replace(',', '').strip()
    try:
        return float(price_str)
    except:
        return 0.0

def parse_datetime(datetime_str):
    """解析时间字符串"""
    if pd.isna(datetime_str):
        return datetime.utcnow()
    
    datetime_str = str(datetime_str).strip()
    
    # 尝试多种格式
    formats = [
        '%Y-%m-%dT%H:%M:%S',
        '%Y-%m-%d %H:%M:%S',
        '%Y-%m-%d',
        '%Y/%m/%d %H:%M:%S',
        '%Y/%m/%d'
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(datetime_str, fmt)
        except:
            continue
    
    # 如果都失败，返回当前时间
    return datetime.utcnow()

def extract_hero_count(title):
    """从标题中提取英雄数量"""
    if pd.isna(title):
        return None
    
    match = re.search(r'英雄数量\s*(\d+)', str(title))
    if match:
        return int(match.group(1))
    return None

def import_data():
    """导入数据到数据库"""
    print("=" * 60)
    print("开始导入数据...")
    print("=" * 60)
    
    seller_id = 2  # 默认使用ID 2
    
    # 读取CSV文件
    print("\n1. 读取CSV文件...")
    try:
        df = pd.read_csv('data.csv', encoding='utf-8')
        print(f"   成功读取 {len(df)} 条记录")
    except Exception as e:
        print(f"   错误: 读取CSV文件失败 - {str(e)}")
        return
    
    # 检查用户ID 2是否存在
    print("\n2. 检查用户ID 2...")
    
    with app.app_context():
        user = User.query.get(2)
        if not user:
            print("   警告: 用户ID 2 不存在，尝试创建...")
            try:
                # 对于SQLite，可以直接插入指定ID
                from sqlalchemy import text
                password_hash = User.hash_password('importer123')
                
                # 先检查是否有其他用户
                first_user = User.query.first()
                if first_user and first_user.id == 1:
                    # 如果ID 1存在，直接插入ID 2
                    db.session.execute(
                        text("""
                            INSERT INTO users (id, username, email, password_hash, role, is_active, created_at, updated_at)
                            VALUES (2, 'data_importer', 'importer@example.com', :pwd, 'user', 1, datetime('now'), datetime('now'))
                        """),
                        {'pwd': password_hash}
                    )
                else:
                    # 如果没有用户，先创建ID 1（如果需要），然后创建ID 2
                    if not first_user:
                        db.session.execute(
                            text("""
                                INSERT INTO users (id, username, email, password_hash, role, is_active, created_at, updated_at)
                                VALUES (1, 'admin', 'admin@example.com', :pwd, 'admin', 1, datetime('now'), datetime('now'))
                            """),
                            {'pwd': User.hash_password('admin123')}
                        )
                    db.session.execute(
                        text("""
                            INSERT INTO users (id, username, email, password_hash, role, is_active, created_at, updated_at)
                            VALUES (2, 'data_importer', 'importer@example.com', :pwd, 'user', 1, datetime('now'), datetime('now'))
                        """),
                        {'pwd': password_hash}
                    )
                
                db.session.commit()
                print("   ✅ 已创建用户ID 2 (用户名: data_importer)")
                seller_id = 2
            except Exception as e:
                print(f"   ⚠️  无法直接创建用户ID 2: {str(e)}")
                print("   尝试创建普通用户...")
                try:
                    new_user = User(
                        username='data_importer',
                        email='importer@example.com',
                        password_hash=User.hash_password('importer123'),
                        role='user',
                        is_active=True
                    )
                    db.session.add(new_user)
                    db.session.commit()
                    seller_id = new_user.id
                    print(f"   ⚠️  创建的用户ID为 {seller_id}，不是2")
                    print(f"   所有账号将使用用户ID {seller_id} 作为卖家")
                except Exception as e2:
                    print(f"   ❌ 创建用户失败: {str(e2)}")
                    print("   请先手动创建用户ID 2，或修改脚本")
                    return
        else:
            print(f"   ✅ 用户ID 2 存在: {user.username}")
            seller_id = 2
    
    # 处理数据
    print("\n3. 处理数据...")
    accounts_to_insert = []
    errors = []
    
    for index, row in df.iterrows():
        try:
            # 解析价格
            price = parse_price(row['价格'])
            if price <= 0:
                continue  # 跳过价格为0或无效的记录
            
            # 解析发布时间
            created_at = parse_datetime(row.get('发布时间', ''))
            
            # 提取英雄数量
            hero_count = extract_hero_count(row['标题'])
            
            # 处理皮肤数量
            skin_count = None
            if pd.notna(row.get('皮肤数量')):
                try:
                    skin_count = int(row['皮肤数量'])
                except:
                    pass
            
            # 创建账号对象
            account = GameAccount(
                seller_id=seller_id,
                title=str(row['标题']),
                description=None,
                price=price,
                predicted_price=None,
                use_predicted_price=False,
                system_version=str(row['系统版本']) if pd.notna(row.get('系统版本')) else None,
                account_type=str(row['账号类型']) if pd.notna(row.get('账号类型')) else None,
                service_area=str(row['服务区']) if pd.notna(row.get('服务区')) else None,
                server=str(row['服务器']) if pd.notna(row.get('服务器')) else None,
                rank=str(row['段位']) if pd.notna(row.get('段位')) else None,
                second_auth=str(row['二次实名']) if pd.notna(row.get('二次实名')) else None,
                vip_level=str(row['贵族等级']) if pd.notna(row.get('贵族等级')) else None,
                skin_count=skin_count,
                hero_count=hero_count,
                anti_addiction=str(row['防沉迷限制']) if pd.notna(row.get('防沉迷限制')) else None,
                status='approved',  # 直接设置为已审核通过
                created_at=created_at
            )
            
            accounts_to_insert.append(account)
            
            if (index + 1) % 1000 == 0:
                print(f"   已处理 {index + 1}/{len(df)} 条记录")
                
        except Exception as e:
            errors.append({
                'row': index + 1,
                'error': str(e),
                'title': str(row.get('标题', ''))[:50]
            })
            continue
    
    print(f"\n   成功处理 {len(accounts_to_insert)} 条记录")
    if errors:
        print(f"   处理失败 {len(errors)} 条记录")
    
    # 批量插入数据库
    print("\n4. 插入数据库...")
    with app.app_context():
        try:
            # 分批插入，每批1000条
            batch_size = 1000
            total = len(accounts_to_insert)
            
            for i in range(0, total, batch_size):
                batch = accounts_to_insert[i:i + batch_size]
                db.session.bulk_save_objects(batch)
                db.session.commit()
                print(f"   已插入 {min(i + batch_size, total)}/{total} 条记录")
            
            print(f"\n✅ 成功导入 {total} 条账号数据！")
            
        except Exception as e:
            db.session.rollback()
            print(f"\n❌ 导入失败: {str(e)}")
            import traceback
            traceback.print_exc()
            return
    
    # 显示错误信息
    if errors:
        print("\n5. 错误信息:")
        print("=" * 60)
        for error in errors[:10]:  # 只显示前10个错误
            print(f"   第 {error['row']} 行: {error['error']}")
            print(f"   标题: {error['title']}")
        if len(errors) > 10:
            print(f"   ... 还有 {len(errors) - 10} 个错误")
    
    print("\n" + "=" * 60)
    print("导入完成！")
    print("=" * 60)

if __name__ == '__main__':
    import_data()
