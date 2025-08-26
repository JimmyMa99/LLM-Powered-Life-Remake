"""
主服务器模块，启动API服务
无状态设计，所有游戏状态由客户端维护
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from server.api import app

if __name__ == '__main__':
    print("启动人生重开模拟器服务器...")
    print("服务器采用无状态设计，所有游戏状态由客户端维护")
    print("多客户端可以同时连接服务器，互不影响")
    app.run(debug=True, host='0.0.0.0', port=9998)
