# 人生重开模拟器 - Web客户端

这是"人生重开模拟器"的Web客户端，提供了图形化界面来体验游戏。

## 部署指南

### 前提条件

1. 已经按照主项目README的说明安装了所有依赖
2. 服务器已经启动并运行在`http://localhost:8080`

### 部署方法

#### 方法1：使用Python内置HTTP服务器

1. 在项目根目录下打开终端
2. 运行以下命令启动一个简单的HTTP服务器：

```bash
# Python 3
cd client_web
python -m http.server 3000
```

3. 在浏览器中访问 `http://localhost:3000`

#### 方法2：使用Node.js的http-server

1. 安装http-server（如果尚未安装）：

```bash
npm install -g http-server
```

2. 在项目根目录下打开终端
3. 运行以下命令：

```bash
cd client_web
http-server -p 3000
```

4. 在浏览器中访问 `http://localhost:3000`

#### 方法3：使用任何Web服务器

您也可以使用任何Web服务器（如Nginx、Apache等）来托管`client_web`目录中的文件。

## 注意事项

1. 确保服务器API地址正确。默认为`http://localhost:8080/api`，如果您的服务器运行在不同的地址或端口，请修改`script.js`文件中的`API_URL`常量。

2. 如果遇到跨域问题，您需要在服务器端启用CORS（跨域资源共享）。

## 跨域问题解决方案

如果您在访问API时遇到跨域问题，请修改服务器端的`server/api.py`文件，添加CORS支持：

```python
from flask import Flask, request, jsonify
from flask_cors import CORS  # 导入CORS

app = Flask(__name__)
CORS(app)  # 启用CORS
```

您需要先安装flask-cors：

```bash
pip install flask-cors
```

## 自定义

- 修改`styles.css`可以自定义界面样式
- 修改`script.js`中的`API_URL`常量可以指向不同的服务器地址