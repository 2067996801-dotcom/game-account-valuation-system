# 游戏账号估价系统

一个基于 Flask、Vue 3 与 XGBoost 的游戏账号估价及交易管理系统。

## 项目结构

```text
.
├── app.py                      # Flask 后端入口
├── models.py                   # 数据库模型
├── routes/                     # 后端 API 路由
├── feature_extractor.py        # 估价特征提取
├── predict.py                  # 模型预测
├── train_model.py              # 模型训练脚本
├── xgb_model.pkl               # 已训练的 XGBoost 模型
├── feature_extractor.pkl       # 特征提取器
├── feature_columns.pkl         # 模型特征列
├── pictures/                   # 项目展示图片资源
└── game_price/                 # Vue 3 前端
    ├── src/
    ├── public/
    ├── package.json
    └── package-lock.json
```

## 技术栈

- 前端：Vue 3、Vite、Vue Router、Pinia、Element Plus、ECharts、Axios
- 后端：Python、Flask、Flask-SQLAlchemy、Flask-JWT-Extended
- 数据分析与估价：Pandas、NumPy、Scikit-learn、XGBoost、Joblib
- 数据库：默认 SQLite，可通过 `DATABASE_URL` 配置

## 本地运行

### 1. 后端

在项目根目录执行：

```bash
python -m venv .venv
```

Windows PowerShell 激活虚拟环境：

```powershell
.\.venv\Scripts\Activate.ps1
```

安装依赖并启动：

```bash
pip install -r requirements.txt
python app.py
```

后端默认监听 `http://localhost:5000`。首次启动会根据模型创建数据库表；本仓库不包含原始运行数据库。

### 2. 前端

新开终端，进入前端目录：

```bash
cd game_price
```

安装依赖：

```bash
npm install
```

将 `.env.example` 复制为 `.env`，确认 API 地址为：

```env
VITE_API_BASE_URL=http://localhost:5000/api
```

启动开发服务器：

```bash
npm run dev
```

Node.js 版本要求见 `game_price/package.json` 的 `engines` 字段。

## 机器学习模型

仓库保留了用于预测的模型文件：

- `xgb_model.pkl`
- `feature_extractor.pkl`
- `feature_columns.pkl`

`train_model.py` 训练脚本需要本地准备 `data.csv`。原始训练数据未包含在本仓库中。

## 数据与文件说明

出于隐私和仓库体积考虑，以下本地运行文件未纳入版本管理：

- `instance/game_account.db`：本地 SQLite 数据库，包含用户、游戏账号、消息、订单等业务记录；请勿公开上传。
- `uploads/`：运行时上传文件目录。
- `game_price/node_modules/`：前端依赖目录，可通过 `npm install` 恢复。
- `__pycache__/`、`.idea/`、`.vscode/`、`.vite/`：缓存或本地开发工具配置。

应用运行时会按需创建数据库及上传目录。

## 安全注意事项

本项目源码中仍有开发阶段的默认密钥和默认管理员初始化逻辑。正式部署或公开仓库前，请检查并替换默认 `SECRET_KEY`、`JWT_SECRET_KEY`，并修改或移除默认管理员初始化逻辑。不要提交真实密码、Token、API Key、个人信息或生产数据库。

## 免责声明

本项目用于毕业设计与技术学习演示。实际估价结果仅供参考。
