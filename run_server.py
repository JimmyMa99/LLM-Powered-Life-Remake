"""
服务器启动脚本
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from server.main import app
from flask_cors import CORS

# 确保CORS配置正确应用
CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)

if __name__ == '__main__':
    print("启动人生重开模拟器服务器...")
    print("服务器采用无状态设计，所有游戏状态由客户端维护")
    print("游戏流程: 生成人生事件 -> 生成可选操作 -> 处理玩家选择")
    print("CORS已启用，允许跨域请求")
    app.run(debug=True, host='0.0.0.0', port=9998)
