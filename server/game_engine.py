"""
游戏引擎模块，负责处理游戏逻辑
"""

import json
import random
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.llm_config import SYSTEM_PROMPTS, AGE_STAGES, BACKGROUND_TYPES, ATTRIBUTE_NAMES
from server.llm_client import LLMClient

class GameEngine:
    """
    游戏引擎类，完全无状态设计
    所有游戏状态由客户端维护，服务器只负责处理请求并返回结果
    """
    def __init__(self):
        self.llm_client = LLMClient()
    
    def initialize_game(self, background_type=None, background_hint=None, context=None):
        """
        初始化游戏，生成玩家初始属性和背景设定
        
        Args:
            background_type: 背景类型（如"现代都市"、"武侠江湖"等）
            background_hint: 用户提供的背景提示词
            context: 可选的上下文信息
            
        Returns:
            dict: 包含初始属性、背景设定和游戏状态的字典
        """
        # 如果没有指定背景类型，随机选择一个
        if not background_type:
            background_type = random.choice(BACKGROUND_TYPES)
        
        # 获取对应背景类型的年龄阶段配置
        age_stages = AGE_STAGES.get(background_type, AGE_STAGES["默认"])
        
        # 获取对应背景类型的属性名称映射
        attribute_names = ATTRIBUTE_NAMES.get(background_type, ATTRIBUTE_NAMES["默认"])
        
        # 生成初始属性
        init_prompt = SYSTEM_PROMPTS["init_game"].format(background_type=background_type)
        messages = [
            {"role": "system", "content": init_prompt}
        ]
        
        if context:
            messages.append({"role": "user", "content": f"上下文信息: {context}"})
        else:
            messages.append({"role": "user", "content": "请为我生成初始属性点数和人生起点描述"})
        
        response = self.llm_client.generate_response(messages)
        
        # 解析LLM返回的属性
        attributes = self._parse_attributes(response)
        
        # 生成背景设定
        background_prompt = SYSTEM_PROMPTS["generate_background"].format(
            background_type=background_type,
            background_hint=background_hint if background_hint else "无"
        )
        
        background_messages = [
            {"role": "system", "content": background_prompt},
            {"role": "user", "content": f"请为背景类型'{background_type}'生成一个详细的世界观设定"}
        ]
        
        if background_hint:
            background_messages[1]["content"] += f"，参考提示词：{background_hint}"
        
        background_response = self.llm_client.generate_response(background_messages)
        
        # 初始化游戏状态
        game_state = {
            "background_type": background_type,
            "background_setting": background_response,
            "attribute_names": attribute_names,
            "attributes": attributes,
            "age": 5,  # 初始年龄设为5岁
            "current_stage": age_stages[0]["name"],
            "life_events": [],
            "game_over": False,
            "age_stages": age_stages,
            "life_origin": response,  # 保存人生起点描述
            "choice_count": 0,  # 添加选择计数器
            "max_choices": 8   # 最大选择次数增加到10
        }
        
        return {
            "status": "success",
            "message": "游戏初始化成功",
            "data": {
                "initial_attributes": attributes,
                "background_type": background_type,
                "background_setting": background_response,
                "game_state": game_state,
                "llm_response": response
            }
        }
    
    def generate_life_event(self, game_state, context=None):
        """
        根据当前游戏状态生成一个人生事件
        
        Args:
            game_state: 当前游戏状态
            context: 可选的上下文信息
            
        Returns:
            dict: 包含生成的人生事件的字典
        """
        # 创建游戏状态的深拷贝，避免修改原始对象
        import copy
        game_state = copy.deepcopy(game_state)
        
        if game_state["game_over"]:
            return {
                "status": "error",
                "message": "游戏已结束"
            }
        
        # 获取背景类型和年龄阶段
        background_type = game_state.get("background_type", "现代都市")
        age_stages = game_state.get("age_stages", AGE_STAGES["默认"])
        
        # 确定当前年龄阶段
        current_stage = self._get_current_stage(game_state["age"], age_stages)
        game_state["current_stage"] = current_stage["name"]
        
        # 格式化提示词，包含年龄和阶段信息
        event_prompt = SYSTEM_PROMPTS["generate_events"].format(
            background_type=background_type,
            age=game_state["age"],
            stage=current_stage["name"]
        )
        
        # 获取属性名称映射
        attribute_names = game_state.get("attribute_names", {})
        
        # 创建带有显示名称的属性字典，用于展示给LLM
        display_attributes = {}
        max_attributes = []
        min_attributes = []
        
        for attr, value in game_state['attributes'].items():
            display_name = attribute_names.get(attr, attr)
            display_attributes[display_name] = value
            
            # 检查属性是否达到极值
            if value >= 10:
                max_attributes.append(display_name)
            elif value <= 1:
                min_attributes.append(display_name)
        
        # 构建提示信息
        prompt = f"玩家当前属性: {json.dumps(display_attributes, ensure_ascii=False)}\n"
        prompt += f"玩家当前年龄: {game_state['age']}岁\n"
        prompt += f"当前人生阶段: {current_stage['name']}\n"
        prompt += f"背景类型: {background_type}\n"
        
        # 添加属性极值信息
        if max_attributes:
            prompt += f"注意：玩家的 {', '.join(max_attributes)} 属性已达到最大值(10)，无法再提升。\n"
        if min_attributes:
            prompt += f"注意：玩家的 {', '.join(min_attributes)} 属性已达到最小值(1)，无法再降低。\n"
            
        prompt += f"请生成一个符合背景设定和年龄的随机事件，这个事件应该包含一个明确的情境或挑战，需要玩家做出选择。"
        
        messages = [
            {"role": "system", "content": event_prompt},
            {"role": "user", "content": prompt}
        ]
        
        if context:
            messages.append({"role": "user", "content": f"额外上下文: {context}"})
        
        response = self.llm_client.generate_response(messages)
        
        # 将事件添加到游戏状态
        event = {
            "description": response,
            "age": game_state["age"]
        }
        
        if "current_event" not in game_state:
            game_state["current_event"] = event
        
        return {
            "status": "success",
            "message": "事件生成成功",
            "data": {
                "event": event,
                "game_state": game_state,
                "llm_response": response
            }
        }
    
    def generate_options(self, game_state, context=None):
        """
        根据当前事件生成可选操作，增强鲁棒性
        
        Args:
            game_state: 当前游戏状态
            context: 可选的上下文信息
            
        Returns:
            dict: 包含可选操作的字典
        """
        # 创建游戏状态的深拷贝，避免修改原始对象
        import copy
        game_state = copy.deepcopy(game_state)
        
        if game_state["game_over"]:
            return {
                "status": "error",
                "message": "游戏已结束"
            }
        
        if "current_event" not in game_state:
            return {
                "status": "error",
                "message": "当前没有活跃事件"
            }
        
        # 检查事件描述中是否已经包含选项
        event_description = copy.deepcopy(game_state['current_event']['description'])
        predefined_options = self._extract_predefined_options(event_description)
        
        if predefined_options and len(predefined_options) >= 3:
            # 如果事件描述中已经包含了选项，直接使用这些选项
            game_state["current_options"] = predefined_options
            return {
                "status": "success",
                "message": "使用预定义选项",
                "data": {
                    "options": predefined_options,
                    "game_state": game_state,
                    "llm_response": "使用事件中预定义的选项"
                }
            }
        
        # 如果没有预定义选项，则生成新的选项
        # 获取背景类型
        background_type = game_state.get("background_type", "现代都市")
        
        # 格式化提示词，包含年龄信息和更明确的指令
        options_prompt = SYSTEM_PROMPTS["generate_options"].format(
            background_type=background_type,
            age=game_state["age"]
        )
        
        # 添加更明确的格式要求
        # 获取属性名称映射
        attribute_names = game_state.get("attribute_names", {})
        
        # 创建带有显示名称的属性字典，用于展示给LLM
        display_attributes = {}
        max_attributes = []
        min_attributes = []
        
        for attr, value in game_state['attributes'].items():
            display_name = attribute_names.get(attr, attr)
            display_attributes[display_name] = value
            
            # 检查属性是否达到极值
            if value >= 10:
                max_attributes.append(display_name)
            elif value <= 1:
                min_attributes.append(display_name)
        
        # 分析事件描述，提取关键情境
        key_situation = self._extract_key_situation(event_description)
        
        user_prompt = f"玩家当前属性: {json.dumps(display_attributes, ensure_ascii=False)}\n"
        user_prompt += f"玩家当前年龄: {game_state['age']}岁\n"
        user_prompt += f"当前人生阶段: {game_state['current_stage']}\n"
        user_prompt += f"当前事件: {event_description}\n\n"
        
        # 添加关键情境提示
        if key_situation:
            user_prompt += f"事件中的关键情境: {key_situation}\n\n"
        
        # 重要提示：确保选项与当前事件直接相关，而不是与之前的选项相关
        user_prompt += f"重要：你生成的选项必须直接回应当前事件中描述的情境，而不是之前的选择或其他上下文。每个选项都应该是对当前事件的直接回应。\n\n"
        user_prompt += f"严格禁止：不要生成与当前事件无关的选项。例如，如果事件描述的是遇到老人，选项就应该是关于如何与老人互动，而不能突然出现与狐狸或其他无关事物相关的选项。\n\n"
        
        # 添加属性极值信息
        if max_attributes:
            user_prompt += f"注意：玩家的 {', '.join(max_attributes)} 属性已达到最大值(10)，无法再提升。\n"
        if min_attributes:
            user_prompt += f"注意：玩家的 {', '.join(min_attributes)} 属性已达到最小值(1)，无法再降低。\n"
        
        user_prompt += f"请仔细阅读上述事件，并生成3个有趣、多样化且富有创意的可选操作，这些选项必须是对事件中描述的具体情境的直接回应。选项应该反映不同的人生态度和价值观，符合{background_type}背景设定。\n"
        user_prompt += f"格式要求：\n"
        user_prompt += f"1. [第一个选项描述 - 必须直接回应事件中的情境，同时有趣生动]\n"
        user_prompt += f"2. [第二个选项描述 - 必须直接回应事件中的情境，同时有趣生动]\n"
        user_prompt += f"3. [第三个选项描述 - 必须直接回应事件中的情境，同时有趣生动]\n"
        
        messages = [
            {"role": "system", "content": options_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        if context:
            messages.append({"role": "user", "content": f"额外上下文: {context}"})
        
        # 尝试最多3次生成选项
        max_attempts = 3
        options = []
        
        for attempt in range(max_attempts):
            response = self.llm_client.generate_response(messages)
            options = self._parse_events(response)
            
            # 如果成功生成了选项，就退出循环
            if len(options) >= 3:
                break
                
            # 如果没有生成足够的选项，添加更明确的提示再试一次
            if attempt < max_attempts - 1:
                messages.append({"role": "user", "content": 
                    "请严格按照以下格式生成3个选项：\n"
                    "1. [第一个选项描述]\n"
                    "2. [第二个选项描述]\n"
                    "3. [第三个选项描述]"
                })
        
        # 确保至少有3个选项
        while len(options) < 3:
            # 根据背景类型生成默认选项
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
            
            # 添加缺少的选项
            for i in range(3 - len(options)):
                if i < len(default_options):
                    options.append(default_options[i])
        
        # 将选项添加到游戏状态
        game_state["current_options"] = options
        
        return {
            "status": "success",
            "message": "选项生成成功",
            "data": {
                "options": options,
                "game_state": game_state,
                "llm_response": response
            }
        }
    
    def _extract_predefined_options(self, event_description):
        """
        从事件描述中提取预定义的选项
        
        Args:
            event_description: 事件描述
            
        Returns:
            list: 预定义选项列表，如果没有找到则返回空列表
        """
        try:
            import re
            
            # 查找选项模式
            options = []
            
            # 模式1: "选项一：xxx\n选项二：xxx\n选项三：xxx"
            option_pattern1 = r'选项[一二三四五六七八九十\d]+[：:]\s*([^\n]+)'
            matches1 = re.findall(option_pattern1, event_description)
            
            if len(matches1) >= 3:
                for i, match in enumerate(matches1[:3]):
                    options.append({
                        "description": match.strip(),
                        "title": f"选项{i+1}",
                        "risk_level": ["low", "medium", "high"][i % 3],
                        "potential_outcomes": ""  # 修正字段名称
                    })
                return options
            
            # 模式2: "1. xxx\n2. xxx\n3. xxx"
            option_pattern2 = r'\d+\.\s*([^\n]+)'
            matches2 = re.findall(option_pattern2, event_description)
            
            if len(matches2) >= 3:
                for i, match in enumerate(matches2[:3]):
                    options.append({
                        "description": match.strip(),
                        "title": f"选项{i+1}",
                        "risk_level": ["low", "medium", "high"][i % 3],
                        "potential_outcomes": ""  # 修正字段名称
                    })
                return options
            
            return []
        except Exception as e:
            print(f"提取预定义选项出错: {e}")
            return []
    
    def process_choice(self, game_state, choice_index, context=None):
        """
        处理玩家的选择
        
        Args:
            game_state: 当前游戏状态
            choice_index: 玩家选择的操作索引
            context: 可选的上下文信息
            
        Returns:
            dict: 包含选择结果和更新后的游戏状态的字典
        """
        # 创建游戏状态的深拷贝，避免修改原始对象
        import copy
        game_state = copy.deepcopy(game_state)
        
        if game_state["game_over"]:
            return {
                "status": "error",
                "message": "游戏已结束"
            }
        
        if "current_options" not in game_state or not game_state["current_options"]:
            return {
                "status": "error",
                "message": "没有可选择的操作"
            }
        
        if choice_index < 0 or choice_index >= len(game_state["current_options"]):
            return {
                "status": "error",
                "message": "无效的选择索引"
            }
        
        if "current_event" not in game_state:
            return {
                "status": "error",
                "message": "当前没有活跃事件"
            }
        
        # 获取背景类型和年龄阶段
        background_type = game_state.get("background_type", "现代都市")
        age_stages = game_state.get("age_stages", AGE_STAGES["默认"])
        
        # 确保深拷贝选项和事件
        import copy
        chosen_option = copy.deepcopy(game_state["current_options"][choice_index])
        current_event = copy.deepcopy(game_state["current_event"])
        
        # 格式化提示词，包含年龄信息
        choice_prompt = SYSTEM_PROMPTS["process_choice"].format(
            background_type=background_type,
            age=game_state["age"]
        )
        
        # 获取属性名称映射
        attribute_names = game_state.get("attribute_names", {})
        
        # 创建带有显示名称的属性字典，用于展示给LLM
        display_attributes = {}
        max_attributes = []
        min_attributes = []
        
        for attr, value in game_state['attributes'].items():
            display_name = attribute_names.get(attr, attr)
            display_attributes[display_name] = value
            
            # 检查属性是否达到极值
            if value >= 10:
                max_attributes.append(display_name)
            elif value <= 1:
                min_attributes.append(display_name)
        
        # 构建提示信息
        prompt = f"玩家当前属性: {json.dumps(display_attributes, ensure_ascii=False)}\n"
        prompt += f"玩家当前年龄: {game_state['age']}岁\n"
        prompt += f"当前人生阶段: {game_state['current_stage']}\n"
        prompt += f"当前事件: {current_event['description']}\n"
        prompt += f"玩家选择的操作: {chosen_option['description']}\n"
        
        # 添加属性极值信息
        if max_attributes:
            prompt += f"注意：玩家的 {', '.join(max_attributes)} 属性已达到最大值(10)，无法再提升。\n"
        if min_attributes:
            prompt += f"注意：玩家的 {', '.join(min_attributes)} 属性已达到最小值(1)，无法再降低。\n"
            
        prompt += f"请描述事件结果和对玩家属性的影响，符合{background_type}背景设定。请严格按照JSON格式返回，不要添加任何额外的文本或标记。"
        
        messages = [
            {"role": "system", "content": choice_prompt},
            {"role": "user", "content": prompt}
        ]
        
        if context:
            messages.append({"role": "user", "content": f"额外上下文: {context}"})
        
        response = self.llm_client.generate_response(messages)
        
        # 解析LLM返回的结果和属性变化，传递游戏状态以便使用属性名称映射
        result = self._parse_result(response, game_state)
        
        # 更新游戏状态
        # 确保attribute_changes字段存在
        if "attribute_changes" in result:
            for attr, change in result["attribute_changes"].items():
                if attr in game_state["attributes"]:
                    game_state["attributes"][attr] += change
                    # 确保属性值在1-10范围内
                    game_state["attributes"][attr] = max(1, min(10, game_state["attributes"][attr]))
        
        # 从结果中获取年龄增长，完全尊重LLM返回的结果
        age_increase = result.get("age_increase", 5)
        if not isinstance(age_increase, int) or age_increase <= 0:
            # 只有在无效值的情况下才使用默认值
            age_increase = 5
            
        # 根据背景类型可能进一步调整年龄增长
        if background_type == "仙侠修真" and "age_increase" not in result:
            # 只有在LLM没有明确指定年龄增长时才应用修仙世界规则
            age_increase = age_increase * 2  # 修仙世界年龄增长更快
            
        game_state["age"] += age_increase
        
        # 处理玩家状态
        player_status = result.get("player_status", "normal")
        game_state["player_status"] = player_status
        
        # 如果玩家死亡或濒死，游戏结束
        if player_status == "dead":
            game_state["game_over"] = True
            game_state["death_reason"] = "意外死亡"
        elif player_status == "dying":
            # 濒死状态有50%概率直接死亡
            if random.random() < 0.5:
                game_state["player_status"] = "dead"
                game_state["game_over"] = True
                game_state["death_reason"] = "病逝"
        
        # 增加选择计数器
        if "choice_count" not in game_state:
            game_state["choice_count"] = 1
        else:
            game_state["choice_count"] += 1
        
        # 这里不再检查最大选择次数，因为下面已经有更完善的检查逻辑
        
        # 记录生命事件
        life_event = {
            "age": game_state["age"] - age_increase,
            "event": current_event["description"],
            "choice": chosen_option["description"],
            "result": result["description"]
        }
        game_state["life_events"].append(life_event)
        
        # 保留当前事件和选项，不再清除
        # 添加已选择的选项索引到游戏状态
        game_state["selected_option_index"] = choice_index
        
        # 检查游戏是否结束
        # 根据背景类型获取最大年龄
        max_age = age_stages[-1]["end_age"]
        
        # 确保不同背景类型有合理的最大年龄限制
        if background_type == "仙侠修真":
            absolute_max_age = 300  # 仙侠世界可以活得更久
        else:
            absolute_max_age = 100  # 普通世界的合理寿命上限
            
        # 如果年龄超过绝对上限或配置的最大年龄，游戏结束
        if game_state["age"] >= min(max_age, absolute_max_age):
            game_state["game_over"] = True
            game_state["death_reason"] = "寿终正寝"
            
        # 检查是否达到最大选择次数
        if game_state.get("choice_count", 0) >= game_state.get("max_choices", 10):
            # 不再直接结束游戏，而是标记为最终选择，让玩家体验更自然的结局
            game_state["is_final_choice"] = True
            # 只有在最后一次选择的结果处理完后才真正结束游戏
            if "is_final_choice" in game_state and game_state.get("is_final_choice_processed", False):
                game_state["game_over"] = True
                game_state["death_reason"] = "人生旅程圆满结束"
            else:
                # 标记这次是最终选择的处理
                game_state["is_final_choice_processed"] = True
        
        return {
            "status": "success",
            "message": "选择处理成功",
            "data": {
                "result": result,
                "game_state": game_state,
                "llm_response": response
            }
        }
    
    def generate_life_summary(self, game_state, context=None):
        """
        生成人生总结
        
        Args:
            game_state: 当前游戏状态
            context: 可选的上下文信息
            
        Returns:
            dict: 包含人生总结的字典
        """
        # 创建游戏状态的深拷贝，避免修改原始对象
        import copy
        game_state = copy.deepcopy(game_state)
        
        if not game_state["game_over"]:
            return {
                "status": "error",
                "message": "游戏尚未结束"
            }
        
        # 获取背景类型
        background_type = game_state.get("background_type", "现代都市")
        
        life_events_text = "\n".join([
            f"年龄 {event['age']}: {event['event']} - 选择: {event.get('choice', '无选择')} - 结果: {event['result']}"
            for event in game_state["life_events"]
        ])
        
        # 格式化提示词
        summary_prompt = SYSTEM_PROMPTS["life_summary"].format(
            background_type=background_type
        )
        
        messages = [
            {"role": "system", "content": summary_prompt},
            {"role": "user", "content": f"玩家最终属性: {json.dumps(game_state['attributes'], ensure_ascii=False)}\n"
                                       f"玩家寿命: {game_state['age']}岁\n"
                                       f"背景类型: {background_type}\n"
                                       f"玩家人生经历:\n{life_events_text}\n"
                                       f"请生成一份符合{background_type}背景设定的人生总结报告和1-100的人生评分"}
        ]
        
        if context:
            messages.append({"role": "user", "content": f"额外上下文: {context}"})
        
        response = self.llm_client.generate_response(messages)
        
        # 解析LLM返回的人生总结和评分
        summary = self._parse_summary(response)
        
        return {
            "status": "success",
            "message": "人生总结生成成功",
            "data": {
                "summary": summary,
                "game_state": game_state,
                "llm_response": response
            }
        }
    
    def _get_current_stage(self, age, age_stages):
        """
        根据年龄获取当前人生阶段
        
        Args:
            age: 当前年龄
            age_stages: 年龄阶段配置列表
            
        Returns:
            dict: 当前年龄阶段
        """
        for stage in age_stages:
            if stage["start_age"] <= age <= stage["end_age"]:
                return stage
        return age_stages[-1]  # 默认返回最后一个阶段
    
    def _parse_attributes(self, response):
        """
        解析LLM返回的属性
        
        使用更强大的解析逻辑，支持多种格式
        """
        try:
            # 尝试直接解析JSON
            if '{' in response and '}' in response:
                json_str = response[response.find('{'):response.rfind('}')+1]
                try:
                    parsed_json = json.loads(json_str)
                    # 检查是否包含所有必要的属性
                    if all(attr in parsed_json for attr in ["智力", "体质", "魅力", "财富"]):
                        return parsed_json
                except:
                    pass
            
            # 如果不是JSON格式，尝试解析文本
            attributes = {
                "智力": 5,
                "体质": 5,
                "魅力": 5,
                "财富": 5
            }
            
            # 查找属性部分
            attr_section = False
            lines = response.split('\n')
            for line in lines:
                line = line.strip()
                
                # 检测属性部分的开始
                if '【属性】' in line or '[属性]' in line or '初始属性:' in line or '初始属性：' in line:
                    attr_section = True
                    continue
                
                # 解析属性行
                if ':' in line or '：' in line:
                    parts = line.replace('：', ':').split(':', 1)
                    if len(parts) == 2:
                        attr_name = parts[0].strip()
                        value_str = parts[1].strip()
                        
                        # 尝试提取数字
                        import re
                        matches = re.findall(r'\d+', value_str)
                        if matches:
                            try:
                                value = int(matches[0])
                                # 检查是否是标准属性名或其变体
                                for std_attr in attributes.keys():
                                    if std_attr in attr_name:
                                        attributes[std_attr] = value
                                        break
                            except ValueError:
                                pass
            
            # 确保属性值在1-10范围内
            for attr in attributes:
                attributes[attr] = max(1, min(10, attributes[attr]))
                
            # 确保总点数不超过20
            total_points = sum(attributes.values())
            if total_points > 20:
                # 按比例缩减
                scale = 20 / total_points
                for attr in attributes:
                    attributes[attr] = max(1, min(10, int(attributes[attr] * scale)))
            
            return attributes
        except Exception as e:
            print(f"解析属性出错: {e}")
            # 返回默认属性
            return {
                "智力": 5,
                "体质": 5,
                "魅力": 5,
                "财富": 5
            }
    
    def _parse_events(self, response):
        """
        解析LLM返回的事件选项，增强鲁棒性
        """
        try:
            # 尝试提取JSON格式的响应
            import re
            json_match = re.search(r'```json\s*(.*?)\s*```', response, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
                try:
                    parsed_json = json.loads(json_str)
                    if "options" in parsed_json and isinstance(parsed_json["options"], list):
                        options = []
                        for opt in parsed_json["options"]:
                            option = {
                                "description": f"{opt.get('title', '')} - {opt.get('description', '')}",
                                "title": opt.get("title", ""),
                                "risk_level": opt.get("risk_level", "medium"),
                                "potential_outcomes": opt.get("potential_outcomes", "")  # 修正字段名称
                            }
                            options.append(option)
                        return options
                except json.JSONDecodeError:
                    pass
            
            # 尝试直接解析JSON
            if '{' in response and '}' in response:
                json_str = response[response.find('{'):response.rfind('}')+1]
                try:
                    parsed_json = json.loads(json_str)
                    if "options" in parsed_json and isinstance(parsed_json["options"], list):
                        options = []
                        for opt in parsed_json["options"]:
                            option = {
                                "description": f"{opt.get('title', '')} - {opt.get('description', '')}",
                                "title": opt.get("title", ""),
                                "risk_level": opt.get("risk_level", "medium"),
                                "potential_outcomes": opt.get("potential_outcomes", "")  # 修正字段名称
                            }
                            options.append(option)
                        return options
                except:
                    pass
            
            # 如果不是JSON格式，尝试解析文本
            options = []
            
            # 尝试解析文本
            lines = response.split('\n')
            current_option = None
            option_count = 0
            
            # 首先尝试查找明确的选项标记
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                    
                # 检查各种可能的选项标记
                if line.startswith(('1.', '2.', '3.', '选项1', '选项2', '选项3', '选择1', '选择2', '选择3', 'A.', 'B.', 'C.')):
                    if current_option:
                        options.append(current_option)
                    
                    # 去除选项标记，只保留描述
                    description = line
                    for prefix in ['1.', '2.', '3.', '选项1', '选项2', '选项3', '选择1', '选择2', '选择3', 'A.', 'B.', 'C.']:
                        if line.startswith(prefix):
                            description = line[len(prefix):].strip()
                            break
                    
                    risk_levels = ["low", "medium", "high"]
                    current_option = {
                        "description": description, 
                        "title": description[:10] + "...",
                        "risk_level": risk_levels[option_count % 3],
                        "potential_outcomes": ""  # 修正字段名称
                    }
                    option_count += 1
            
            if current_option:
                options.append(current_option)
            
            # 如果没有找到明确的选项，尝试将整个响应分成几个部分
            if not options:
                parts = response.split('\n\n')
                if len(parts) >= 3:
                    for i, part in enumerate(parts[:3]):
                        risk_levels = ["low", "medium", "high"]
                        options.append({
                            "description": part.strip(),
                            "title": f"选项{i+1}",
                            "risk_level": risk_levels[i % 3],
                            "potential_outcomes": ""  # 修正字段名称
                        })
            
            return options
        except Exception as e:
            print(f"解析事件选项出错: {e}")
            # 返回默认选项
            return [
                {"description": "积极面对挑战", "attribute_changes": {"体质": 1}},
                {"description": "寻求他人帮助", "attribute_changes": {"魅力": 1}},
                {"description": "冷静分析情况", "attribute_changes": {"智力": 1}}
            ]
    
    def _parse_result(self, response, game_state=None):
        """
        解析LLM返回的结果和属性变化
        解析纯文本格式的结果
        """
        try:
            # 初始化结果字典
            result = {
                "description": "",
                "title": "事件结果",
                "attribute_changes": {},
                "age_increase": 5,  # 默认增加5岁
                "player_status": "normal",
                "special_achievement": ""
            }
            
            # 提取标题
            import re
            title_match = re.search(r'【([^】]*)】', response)
            if title_match:
                result["title"] = title_match.group(1)
            
            # 提取描述（标题和属性变化之间的部分）
            description = response
            
            # 移除标题部分
            description = re.sub(r'【[^】]*】\s*\n*', '', description)
            
            # 移除属性变化部分
            attr_change_index = description.find('【属性变化】')
            if attr_change_index != -1:
                description = description[:attr_change_index].strip()
            
            # 移除年龄增长部分
            age_increase_index = description.find('【年龄增长】')
            if age_increase_index != -1:
                description = description[:age_increase_index].strip()
            
            # 移除特殊成就部分
            achievement_index = description.find('【特殊成就】')
            if achievement_index != -1:
                description = description[:achievement_index].strip()
            
            # 移除状态部分
            status_index = description.find('【状态】')
            if status_index != -1:
                description = description[:status_index].strip()
            
            # 清理多余的空行和前后空白
            description = re.sub(r'\n{3,}', '\n\n', description)
            description = description.strip()
            
            result["description"] = description
            
            # 提取属性变化
            attr_change_match = re.search(r'【属性变化】\s*([\s\S]*?)(?=【|$)', response)
            if attr_change_match:
                attr_changes_text = attr_change_match.group(1)
                attr_lines = attr_changes_text.strip().split('\n')
                
                for line in attr_lines:
                    line = line.strip()
                    if not line:
                        continue
                    
                    # 尝试匹配"属性: +/-数值"格式
                    attr_match = re.search(r'([^:：]+)[：:]\s*([+-]?\d+)', line)
                    if attr_match:
                        attr_name = attr_match.group(1).strip()
                        attr_value = int(attr_match.group(2))
                        
                        # 检查是否是标准属性名
                        if attr_name in ["智力", "体质", "魅力", "财富"]:
                            result["attribute_changes"][attr_name] = attr_value
                        else:
                            # 检查是否是显示名称
                            attribute_names = game_state.get("attribute_names", {})
                            for std_attr, display_name in attribute_names.items():
                                if attr_name == display_name:
                                    result["attribute_changes"][std_attr] = attr_value
                                    break
            
            # 提取年龄增长
            age_increase_match = re.search(r'【年龄增长】\s*(\d+)年', response)
            if age_increase_match:
                result["age_increase"] = int(age_increase_match.group(1))
            
            # 提取特殊成就
            achievement_match = re.search(r'【特殊成就】\s*([\s\S]*?)(?=【|$)', response)
            if achievement_match:
                result["special_achievement"] = achievement_match.group(1).strip()
            
            # 检测玩家状态
            if '死亡' in response or 'dead' in response.lower():
                result["player_status"] = "dead"
            elif '濒死' in response or 'dying' in response.lower():
                result["player_status"] = "dying"
            elif '受伤' in response or 'injured' in response.lower():
                result["player_status"] = "injured"
            
            # 如果没有提取到任何内容，使用整个响应作为描述
            if not result["description"]:
                result["description"] = response
            
            # 如果没有提取到描述，使用整个响应作为描述
            if not result["description"]:
                result["description"] = response
            
            # 获取属性名称映射（如果有）
            attribute_names = {}
            if game_state and "attribute_names" in game_state:
                attribute_names = game_state["attribute_names"]
            
            # 创建反向映射（显示名称 -> 标准属性名）
            reverse_attr_map = {}
            for std_attr, display_name in attribute_names.items():
                reverse_attr_map[display_name] = std_attr
            
            # 查找属性变化部分
            attr_change_section = False
            lines = response.split('\n')
            for line in lines:
                line = line.strip()
                
                # 检测属性变化部分的开始
                if '【属性变化】' in line or '[属性变化]' in line or '属性变化:' in line or '属性变化：' in line:
                    attr_change_section = True
                    continue
                
                # 检测玩家状态
                if '死亡' in line or 'dead' in line.lower():
                    result["player_status"] = "dead"
                elif '濒死' in line or 'dying' in line.lower():
                    result["player_status"] = "dying"
                elif '受伤' in line or 'injured' in line.lower():
                    result["player_status"] = "injured"
                
                # 如果在属性变化部分，解析每一行
                if attr_change_section and line:
                    # 跳过空行或分隔线
                    if line == '---' or not line:
                        continue
                        
                    # 尝试解析"属性: +/-数值"格式
                    if ':' in line or '：' in line:
                        parts = line.replace('：', ':').split(':', 1)
                        if len(parts) == 2:
                            attr_name = parts[0].strip()
                            value_str = parts[1].strip()
                            
                            # 尝试提取数字
                            import re
                            matches = re.findall(r'[+-]?\d+', value_str)
                            if matches:
                                try:
                                    value = int(matches[0])
                                    
                                    # 检查是否是标准属性名
                                    if attr_name in ["智力", "体质", "魅力", "财富"]:
                                        result["attribute_changes"][attr_name] = value
                                    else:
                                        # 检查是否是显示名称
                                        if attr_name in reverse_attr_map:
                                            std_attr = reverse_attr_map[attr_name]
                                            result["attribute_changes"][std_attr] = value
                                except ValueError:
                                    pass
                
                # 如果不在属性变化部分，但行中包含属性变化信息
                elif not attr_change_section:
                    # 检查标准属性名
                    for attr in ["智力", "体质", "魅力", "财富"]:
                        if attr in line and ('+' in line or '-' in line):
                            # 尝试提取数字
                            import re
                            matches = re.findall(r'[+-]?\d+', line)
                            if matches:
                                try:
                                    result["attribute_changes"][attr] = int(matches[0])
                                except ValueError:
                                    pass
                    
                    # 检查显示名称
                    for display_name in reverse_attr_map:
                        std_attr = reverse_attr_map[display_name]
                        if display_name in line and display_name != std_attr and ('+' in line or '-' in line):
                            # 尝试提取数字
                            import re
                            matches = re.findall(r'[+-]?\d+', line)
                            if matches:
                                try:
                                    result["attribute_changes"][std_attr] = int(matches[0])
                                except ValueError:
                                    pass
            
            return result
        except Exception as e:
            print(f"解析结果出错: {e}")
            # 返回默认结果
            return {
                "description": response,
                "title": "事件结果",
                "attribute_changes": {},
                "age_increase": 5,
                "player_status": "normal",
                "special_achievement": ""
            }
    
    def _parse_summary(self, response):
        """
        解析LLM返回的人生总结
        
        Args:
            response: LLM的响应
            
        Returns:
            dict: 包含人生总结和评分的字典
        """
        try:
            # 初始化结果字典
            summary = {
                "content": response,
                "score": 50  # 默认分数
            }
            
            # 尝试提取分数
            import re
            score_match = re.search(r'(\d{1,3})[分/\s]*100', response)
            if score_match:
                try:
                    score = int(score_match.group(1))
                    # 确保分数在1-100范围内
                    summary["score"] = max(1, min(100, score))
                except ValueError:
                    pass
            
            return summary
        except Exception as e:
            print(f"解析总结出错: {e}")
            # 返回默认总结
            return {
                "content": response,
                "score": 50
            }
    
    def _extract_key_situation(self, event_description):
        """
        从事件描述中提取关键情境
        
        Args:
            event_description: 事件描述
            
        Returns:
            str: 关键情境
        """
        try:
            # 简单的启发式方法提取关键情境
            import re
            
            # 尝试查找问题或挑战
            question_patterns = [
                r'([^。？！.?!]+[？?][^。？！.?!]*)',  # 寻找问号结尾的句子
                r'([^。？！.?!]*(该如何|怎么办|如何应对|如何选择|该做什么)[^。？！.?!]*)',  # 寻找包含决策词的句子
                r'([^。？！.?!]*(面临|遇到|出现|发生)[^。？！.?!]*)',  # 寻找包含情境词的句子
                r'([^。？！.?!]*(挑战|困境|抉择|选择|决定)[^。？！.?!]*)'  # 寻找包含决策名词的句子
            ]
            
            for pattern in question_patterns:
                matches = re.findall(pattern, event_description)
                if matches:
                    # 返回最长的匹配
                    return max(matches, key=len)[0] if isinstance(matches[0], tuple) else max(matches, key=len)
            
            # 如果没有找到明确的问题或挑战，返回最后一句话
            sentences = re.split(r'[。？！.?!]', event_description)
            sentences = [s.strip() for s in sentences if s.strip()]
            if sentences:
                return sentences[-1]
            
            return ""
        except Exception as e:
            print(f"提取关键情境出错: {e}")
            return ""
