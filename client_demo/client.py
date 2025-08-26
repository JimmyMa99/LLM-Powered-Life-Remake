"""
客户端演示程序，通过终端与服务器交互
"""

import sys
import os
import json
import requests
import time
import random

# 服务器URL
SERVER_URL = "http://127.0.0.1:9998/api"

def print_header(text):
    """打印带有分隔线的标题"""
    print("\n" + "=" * 50)
    print(text.center(50))
    print("=" * 50 + "\n")

def print_attributes(attributes, attribute_names=None):
    """打印属性值"""
    print("\n【当前属性】")
    for attr, value in attributes.items():
        display_name = attribute_names.get(attr, attr) if attribute_names else attr
        print(f"{display_name}: {'★' * value}{'☆' * (10 - value)} ({value}/10)")
    print()

def get_background_types():
    """获取可用的背景类型"""
    try:
        response = requests.get(f"{SERVER_URL}/background_types")
        data = response.json()
        
        if data["status"] == "success":
            return data["data"]["background_types"]
        else:
            print(f"错误: {data['message']}")
            return ["现代都市"]  # 默认背景类型
    except Exception as e:
        print(f"连接服务器失败: {e}")
        return ["现代都市"]  # 默认背景类型

def initialize_game(background_type=None, background_hint=None):
    """初始化游戏"""
    print_header("人生重开模拟器")
    
    if background_type:
        print(f"选择的背景类型: {background_type}")
    if background_hint:
        print(f"自定义背景提示词: {background_hint}")
    
    print("正在初始化你的人生...")
    
    try:
        response = requests.post(f"{SERVER_URL}/initialize", json={
            "background_type": background_type,
            "background_hint": background_hint,
            "context": "请生成一个有趣的初始人生"
        })
        data = response.json()
        
        if data["status"] == "success":
            game_state = data["data"]["game_state"]
            
            print("\n【背景设定】")
            print(data["data"]["background_setting"])
            
            print("\n【人生起点】")
            print(data["data"]["llm_response"])
            
            attribute_names = game_state.get("attribute_names", {})
            print_attributes(game_state["attributes"], attribute_names)
            
            return game_state
        else:
            print(f"错误: {data['message']}")
            return None
    except Exception as e:
        print(f"连接服务器失败: {e}")
        return None

def generate_life_event(game_state):
    """生成人生事件"""
    print(f"\n【当前年龄】: {game_state['age']}岁")
    print(f"【当前阶段】: {game_state['current_stage']}")
    print("\n正在生成人生事件...")
    
    try:
        response = requests.post(f"{SERVER_URL}/generate_life_event", json={
            "game_state": game_state,
            "context": "请生成一个有趣且符合角色特点的生活事件"
        })
        data = response.json()
        
        if data["status"] == "success":
            event = data["data"]["event"]
            game_state = data["data"]["game_state"]
            
            print("\n【人生事件】")
            print(event["description"])
            
            return game_state
        else:
            print(f"错误: {data['message']}")
            return game_state
    except Exception as e:
        print(f"连接服务器失败: {e}")
        return game_state

def generate_options(game_state):
    """生成可选操作，增强鲁棒性"""
    print("\n正在生成可选操作...")
    
    # 最多尝试3次
    max_attempts = 3
    for attempt in range(max_attempts):
        try:
            response = requests.post(f"{SERVER_URL}/generate_options", json={
                "game_state": game_state,
                "context": "请生成多样化且有趣的选择，严格按照格式要求输出"
            })
            data = response.json()
            
            if data["status"] == "success" and "options" in data["data"] and len(data["data"]["options"]) > 0:
                options = data["data"]["options"]
                game_state = data["data"]["game_state"]
                
                print("\n【可选操作】")
                for i, option in enumerate(options):
                    print(f"{i+1}. {option['description']}")
                    if option.get("attribute_changes") and isinstance(option["attribute_changes"], dict):
                        # 使用背景相关的属性名称
                        attribute_names = game_state.get("attribute_names", {})
                        changes = []
                        for attr, change in option["attribute_changes"].items():
                            display_name = attribute_names.get(attr, attr)
                            changes.append(f"{display_name} {change:+d}")
                        print(f"   预期影响: {', '.join(changes)}")
                
                return game_state
            else:
                # 如果不是最后一次尝试，则重试
                if attempt < max_attempts - 1:
                    print("选项生成失败，正在重试...")
                    time.sleep(1)
                    continue
                else:
                    # 最后一次尝试失败，生成默认选项
                    print("\n【可选操作】")
                    
                    # 根据背景类型生成默认选项
                    background_type = game_state.get("background_type", "现代都市")
                    if background_type == "武侠江湖":
                        default_options = [
                            {"description": "运用武功解决问题", "attribute_changes": {"体质": 1}},
                            {"description": "寻求师门帮助", "attribute_changes": {"魅力": 1}},
                            {"description": "智取化解危机", "attribute_changes": {"智力": 1}}
                        ]
                    elif background_type == "仙侠修真":
                        default_options = [
                            {"description": "使用法术应对", "attribute_changes": {"智力": 1}},
                            {"description": "闭关修炼提升修为", "attribute_changes": {"体质": 1}},
                            {"description": "结交仙友寻求帮助", "attribute_changes": {"魅力": 1}}
                        ]
                    else:
                        default_options = [
                            {"description": "积极面对挑战", "attribute_changes": {"体质": 1}},
                            {"description": "寻求他人帮助", "attribute_changes": {"魅力": 1}},
                            {"description": "冷静分析情况", "attribute_changes": {"智力": 1}}
                        ]
                    
                    # 显示默认选项
                    for i, option in enumerate(default_options):
                        print(f"{i+1}. {option['description']}")
                        if option["attribute_changes"] and isinstance(option["attribute_changes"], dict):
                            attribute_names = game_state.get("attribute_names", {})
                            changes = []
                            for attr, change in option["attribute_changes"].items():
                                display_name = attribute_names.get(attr, attr)
                                changes.append(f"{display_name} {change:+d}")
                            print(f"   预期影响: {', '.join(changes)}")
                    
                    # 更新游戏状态
                    game_state["current_options"] = default_options
                    return game_state
        except Exception as e:
            # 如果不是最后一次尝试，则重试
            if attempt < max_attempts - 1:
                print(f"连接服务器失败，正在重试... ({e})")
                time.sleep(1)
                continue
            else:
                print(f"连接服务器失败: {e}")
                # 生成默认选项
                print("\n【可选操作】")
                
                # 根据背景类型生成默认选项
                background_type = game_state.get("background_type", "现代都市")
                default_options = [
                    {"description": "积极面对挑战", "attribute_changes": {"体质": 1}},
                    {"description": "寻求他人帮助", "attribute_changes": {"魅力": 1}},
                    {"description": "冷静分析情况", "attribute_changes": {"智力": 1}}
                ]
                
                # 显示默认选项
                for i, option in enumerate(default_options):
                    print(f"{i+1}. {option['description']}")
                    if option["attribute_changes"] and isinstance(option["attribute_changes"], dict):
                        attribute_names = game_state.get("attribute_names", {})
                        changes = []
                        for attr, change in option["attribute_changes"].items():
                            display_name = attribute_names.get(attr, attr)
                            changes.append(f"{display_name} {change:+d}")
                        print(f"   预期影响: {', '.join(changes)}")
                
                # 更新游戏状态
                game_state["current_options"] = default_options
                return game_state

def process_choice(game_state, choice_index):
    """处理玩家选择"""
    print(f"\n你选择了: {game_state['current_options'][choice_index]['description']}")
    print("正在处理你的选择...")
    
    try:
        response = requests.post(f"{SERVER_URL}/process_choice", json={
            "game_state": game_state,
            "choice_index": choice_index,
            "context": "请生成详细的事件结果描述"
        })
        data = response.json()
        
        if data["status"] == "success":
            result = data["data"]["result"]
            game_state = data["data"]["game_state"]
            
            print(f"\n【事件结果】\n{result['description']}")
            
            if result["attribute_changes"]:
                print("\n【属性变化】")
                attribute_names = game_state.get("attribute_names", {})
                for attr, change in result["attribute_changes"].items():
                    display_name = attribute_names.get(attr, attr)
                    print(f"{display_name}: {change:+d}")
            
            print_attributes(game_state["attributes"], game_state.get("attribute_names"))
            
            return game_state
        else:
            print(f"错误: {data['message']}")
            return game_state
    except Exception as e:
        print(f"连接服务器失败: {e}")
        return game_state

def generate_life_summary(game_state):
    """生成人生总结"""
    print_header("人生总结")
    print("正在生成你的人生总结...")
    
    try:
        response = requests.post(f"{SERVER_URL}/life_summary", json={
            "game_state": game_state,
            "context": "请生成一个感人且有深度的人生总结"
        })
        data = response.json()
        
        if data["status"] == "success":
            summary = data["data"]["summary"]
            
            print(f"\n{summary['content']}")
            print(f"\n【最终评分】: {summary['score']}/100")
            
            return True
        else:
            print(f"错误: {data['message']}")
            return False
    except Exception as e:
        print(f"连接服务器失败: {e}")
        return False

def save_game_state(game_state, filename="game_save.json"):
    """保存游戏状态到文件"""
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(game_state, f, ensure_ascii=False, indent=2)
        print(f"\n游戏已保存到 {filename}")
        return True
    except Exception as e:
        print(f"保存游戏失败: {e}")
        return False

def load_game_state(filename="game_save.json"):
    """从文件加载游戏状态"""
    try:
        if os.path.exists(filename):
            with open(filename, 'r', encoding='utf-8') as f:
                game_state = json.load(f)
            print(f"\n已加载游戏存档 {filename}")
            return game_state
        else:
            print("没有找到游戏存档")
            return None
    except Exception as e:
        print(f"加载游戏失败: {e}")
        return None

def main():
    """主函数"""
    print_header("人生重开模拟器 - 多背景版")
    
    # 询问是否加载存档
    load_save = input("是否加载游戏存档？(y/n): ").lower() == 'y'
    
    if load_save:
        game_state = load_game_state()
        if not game_state:
            print("加载存档失败，开始新游戏")
            # 获取背景类型选择
            background_type, background_hint = select_background()
            game_state = initialize_game(background_type, background_hint)
    else:
        # 获取背景类型选择
        background_type, background_hint = select_background()
        # 初始化游戏
        game_state = initialize_game(background_type, background_hint)
    
    if not game_state:
        print("游戏初始化失败，请检查服务器是否运行")
        return
    
    # 游戏主循环
    try:
        while not game_state.get("game_over", False):
            # 生成人生事件
            game_state = generate_life_event(game_state)
            
            # 生成可选操作
            game_state = generate_options(game_state)
            
            # 获取玩家选择
            choice = -1
            current_options = game_state.get("current_options", [])
            if not current_options:
                # 如果没有选项，创建默认选项
                current_options = [
                    {"description": "积极面对挑战", "attribute_changes": {"体质": 1}},
                    {"description": "寻求他人帮助", "attribute_changes": {"魅力": 1}},
                    {"description": "冷静分析情况", "attribute_changes": {"智力": 1}}
                ]
                game_state["current_options"] = current_options
                
                print("\n【可选操作】")
                for i, option in enumerate(current_options):
                    print(f"{i+1}. {option['description']}")
            
            while choice < 0 or choice >= len(current_options):
                try:
                    print("\n你要如何应对这个事件？")
                    for i, option in enumerate(current_options):
                        print(f"{i+1}. {option['description']}")
                    print("0. 保存游戏并退出")
                    
                    choice_input = input("\n请选择一个操作 (输入对应数字): ")
                    
                    if choice_input == "0":
                        save_game_state(game_state)
                        print("游戏已保存，下次再见！")
                        return
                    
                    choice = int(choice_input) - 1
                    if choice < 0 or choice >= len(current_options):
                        print("无效的选择，请重新输入")
                except ValueError:
                    print("请输入有效的数字")
            
            # 处理选择
            game_state = process_choice(game_state, choice)
            
            # 暂停一下，让玩家有时间阅读
            time.sleep(1)
            
            # 每次事件后询问是否保存
            if input("\n是否保存游戏？(y/n): ").lower() == 'y':
                save_game_state(game_state)
    
    except KeyboardInterrupt:
        print("\n\n游戏被中断")
        if input("是否保存游戏？(y/n): ").lower() == 'y':
            save_game_state(game_state)
        return
    
    # 游戏结束，生成人生总结
    generate_life_summary(game_state)

def select_background():
    """选择游戏背景"""
    print("\n请选择游戏背景类型：")
    
    # 获取可用的背景类型
    background_types = get_background_types()
    
    # 显示背景类型选项
    for i, bg_type in enumerate(background_types):
        print(f"{i+1}. {bg_type}")
    print(f"{len(background_types)+1}. 随机选择")
    print(f"{len(background_types)+2}. 自定义背景")
    
    # 获取用户选择
    choice = -1
    while choice < 0 or choice > len(background_types) + 2:
        try:
            choice = int(input("\n请选择背景类型 (输入对应数字): "))
            if choice < 1 or choice > len(background_types) + 2:
                print("无效的选择，请重新输入")
        except ValueError:
            print("请输入有效的数字")
    
    # 处理用户选择
    if choice == len(background_types) + 1:
        # 随机选择
        background_type = random.choice(background_types)
        print(f"随机选择了背景: {background_type}")
        return background_type, None
    elif choice == len(background_types) + 2:
        # 自定义背景
        background_type = input("请输入背景类型名称 (如'科幻未来'): ")
        background_hint = input("请输入背景提示词 (如'赛博朋克2077'): ")
        return background_type, background_hint
    else:
        # 选择预定义背景
        return background_types[choice-1], None

if __name__ == "__main__":
    main()