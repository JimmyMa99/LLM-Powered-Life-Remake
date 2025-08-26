"""
API服务模块，提供HTTP接口
无状态设计，所有游戏状态由客户端维护
"""

import json
from flask import Flask, request, jsonify
from flask_cors import CORS  # 导入CORS支持
from server.game_engine import GameEngine
from config.llm_config import BACKGROUND_TYPES

app = Flask(__name__)
# 配置CORS，明确允许来自特定源的请求
CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)

@app.route('/api/background_types', methods=['GET'])
def get_background_types():
    """
    获取可用的背景类型
    """
    return jsonify({
        "status": "success",
        "message": "获取背景类型成功",
        "data": {
            "background_types": BACKGROUND_TYPES
        }
    })

@app.route('/api/initialize', methods=['POST'])
def initialize_game():
    """
    初始化游戏API
    完全无状态，每个请求创建新的GameEngine实例
    """
    data = request.json
    background_type = data.get('background_type')
    background_hint = data.get('background_hint')
    context = data.get('context')
    
    # 每个请求创建新的GameEngine实例
    game_engine = GameEngine()
    result = game_engine.initialize_game(background_type, background_hint, context)
    return jsonify(result)

@app.route('/api/generate_life_event', methods=['POST'])
def generate_life_event():
    """
    生成人生事件API
    完全无状态，每个请求创建新的GameEngine实例
    """
    data = request.json
    game_state = data.get('game_state')
    context = data.get('context')
    
    if not game_state:
        return jsonify({
            "status": "error",
            "message": "缺少游戏状态"
        })
    
    # 每个请求创建新的GameEngine实例
    game_engine = GameEngine()
    result = game_engine.generate_life_event(game_state, context)
    return jsonify(result)

@app.route('/api/generate_options', methods=['POST'])
def generate_options():
    """
    生成可选操作API
    完全无状态，每个请求创建新的GameEngine实例
    """
    data = request.json
    game_state = data.get('game_state')
    context = data.get('context')
    
    if not game_state:
        return jsonify({
            "status": "error",
            "message": "缺少游戏状态"
        })
    
    # 每个请求创建新的GameEngine实例
    game_engine = GameEngine()
    result = game_engine.generate_options(game_state, context)
    return jsonify(result)

@app.route('/api/process_choice', methods=['POST'])
def process_choice():
    """
    处理玩家选择API
    完全无状态，每个请求创建新的GameEngine实例
    """
    data = request.json
    game_state = data.get('game_state')
    choice_index = data.get('choice_index')
    context = data.get('context')
    
    if not game_state:
        return jsonify({
            "status": "error",
            "message": "缺少游戏状态"
        })
    
    if choice_index is None:
        return jsonify({
            "status": "error",
            "message": "缺少选择索引"
        })
    
    # 每个请求创建新的GameEngine实例
    game_engine = GameEngine()
    result = game_engine.process_choice(game_state, choice_index, context)
    return jsonify(result)

@app.route('/api/life_summary', methods=['POST'])
def life_summary():
    """
    生成人生总结API
    完全无状态，每个请求创建新的GameEngine实例
    """
    data = request.json
    game_state = data.get('game_state')
    context = data.get('context')
    
    if not game_state:
        return jsonify({
            "status": "error",
            "message": "缺少游戏状态"
        })
    
    # 每个请求创建新的GameEngine实例
    game_engine = GameEngine()
    result = game_engine.generate_life_summary(game_state, context)
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8080)