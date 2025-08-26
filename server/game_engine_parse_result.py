def _parse_result(self, response, game_state=None):
    """
    解析LLM返回的结果和属性变化
    """
    try:
        # 首先尝试直接解析整个响应为JSON
        try:
            parsed_result = json.loads(response)
            # 转换为标准格式
            result = {
                "description": parsed_result.get("result_description", ""),
                "title": parsed_result.get("result_title", ""),
                "attribute_changes": parsed_result.get("attribute_changes", {}),
                "age_increase": parsed_result.get("age_increase", 5),
                "player_status": parsed_result.get("player_status", "normal"),
                "special_achievement": parsed_result.get("special_achievement", "")
            }
            return result
        except json.JSONDecodeError:
            # 如果整个响应不是有效的JSON，尝试提取JSON部分
            pass
        
        # 尝试提取JSON格式的响应
        import re
        json_match = re.search(r'```json\s*(.*?)\s*```', response, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
            try:
                parsed_result = json.loads(json_str)
                # 转换为标准格式
                result = {
                    "description": parsed_result.get("result_description", ""),
                    "title": parsed_result.get("result_title", ""),
                    "attribute_changes": parsed_result.get("attribute_changes", {}),
                    "age_increase": parsed_result.get("age_increase", 5),
                    "player_status": parsed_result.get("player_status", "normal"),
                    "special_achievement": parsed_result.get("special_achievement", "")
                }
                return result
            except json.JSONDecodeError:
                pass
        
        # 尝试直接提取JSON对象
        if '{' in response and '}' in response:
            json_str = response[response.find('{'):response.rfind('}')+1]
            try:
                parsed_result = json.loads(json_str)
                # 转换为标准格式
                result = {
                    "description": parsed_result.get("result_description", ""),
                    "title": parsed_result.get("result_title", ""),
                    "attribute_changes": parsed_result.get("attribute_changes", {}),
                    "age_increase": parsed_result.get("age_increase", 5),
                    "player_status": parsed_result.get("player_status", "normal"),
                    "special_achievement": parsed_result.get("special_achievement", "")
                }
                return result
            except:
                pass
        
        # 如果所有JSON解析尝试都失败，使用原始响应作为描述
        result = {
            "description": response,
            "title": "事件结果",
            "attribute_changes": {},
            "age_increase": 5,  # 默认增加5岁
            "player_status": "normal",
            "special_achievement": ""
        }
        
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
                                    for display_name, std_attr in reverse_attr_map.items():
                                        if attr_name == display_name:
                                            result["attribute_changes"][std_attr] = value
                                            break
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
                for display_name, std_attr in reverse_attr_map.items():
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