"""
客户端启动脚本
人生重开模拟器 - 事件-选择流程版
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from client_demo.client import main

if __name__ == '__main__':
    print("启动人生重开模拟器客户端...")
    print("游戏流程: 生成人生事件 -> 生成可选操作 -> 处理玩家选择")
    main()
