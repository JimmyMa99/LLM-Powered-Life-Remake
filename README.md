# LLM驱动的人生重开模拟器

这是一个由大型语言模型(LLM)驱动的"人生重开模拟器"游戏。游戏中的所有选项、评分和结果都由LLM生成，提供了高度动态和个性化的游戏体验。

## 在线试玩

您可以通过以下链接在线试玩本游戏：

[人生重开模拟器 - 多背景版](http://8.134.183.168:9999/)

## 设计特点

- **无状态服务器**: 服务器不保存任何游戏状态，完全依赖客户端传递的上下文
- **多客户端支持**: 多个客户端可以同时连接服务器，互不影响
- **LLM驱动**: 所有游戏内容由LLM动态生成，确保每次游戏体验的独特性
- **事件-选择流程**: 游戏先生成人生事件，然后为该事件生成可选操作，而不是直接让用户选择事件
- **多背景世界观**: 支持多种背景类型（武侠江湖、仙侠修真、科技未来等），每种背景有独特的属性名称和年龄阶段
- **自定义背景**: 允许用户输入自定义背景提示词，创造独特的游戏体验

## 项目结构

```
.
├── README.md                 # 项目说明文档
├── config/                   # 配置文件目录
│   └── llm_config.py         # LLM API配置和游戏设置
├── server/                   # 服务端代码
│   ├── api.py                # API接口
│   ├── game_engine.py        # 游戏引擎
│   ├── llm_client.py         # LLM客户端
│   └── main.py               # 主服务器
└── client_demo/              # 客户端演示
    └── client.py             # 终端客户端
```

## 安装依赖

```bash
pip install flask requests openai
```

## 配置

在使用前，请确保在 `config/llm_config.py` 中配置了正确的API密钥和URL：

```python
LLM_API_KEY = "your_api_key"
LLM_BASE_URL = "https://api.example.com/v1/"
LLM_MODEL = "model_name"
```

## 运行服务器

```bash
python run_server.py
```

服务器默认在 `http://localhost:9998` 上运行。

## 运行客户端演示

### 终端客户端

```bash
python run_client.py
```

### Web客户端

我们还提供了一个带有图形界面的Web客户端，可以通过浏览器访问：

1. 确保已安装flask-cors：
```bash
pip install flask-cors
```

2. 启动服务器：
```bash
python run_server.py
```

3. 启动Web客户端（选择以下任一方法）：

使用Python内置HTTP服务器：
```bash
cd client_web
python -m http.server 3000
```

或使用Node.js的http-server（需要先安装）：
```bash
npm install -g http-server
cd client_web
http-server -p 3000
```

4. 在浏览器中访问：`http://localhost:3000`

Web客户端提供了更加直观的图形界面，支持以下功能：
- 选择或自定义背景世界观
- 可视化属性面板
- 交互式事件和选项展示
- 游戏存档和加载

## 游戏流程

1. **选择背景类型**: 用户可以选择预定义的背景类型（如现代都市、武侠江湖、仙侠修真等），也可以输入自定义背景提示词
2. **初始化游戏**: 系统根据选择的背景生成初始属性和背景设定
3. **生成人生事件**: 系统根据当前年龄和属性生成一个随机事件
4. **生成可选操作**: 系统为该事件生成多个可选的应对方式
5. **玩家选择**: 玩家选择一个操作，系统生成结果并更新属性
6. **重复3-5**: 直到达到最大年龄
7. **生成人生总结**: 系统根据玩家的选择和最终属性生成人生总结和评分

## API接口说明

服务器提供以下JSON API接口，所有接口都是无状态的，完全依赖客户端传递的上下文信息：

### 1. 获取背景类型

**请求**:
```
GET /api/background_types
```

**响应**:
```json
{
  "status": "success",
  "message": "获取背景类型成功",
  "data": {
    "background_types": [
      "现代都市",
      "武侠江湖",
      "仙侠修真",
      "科技未来",
      "奇幻魔法",
      "末世求生",
      "古代王朝",
      "校园生活"
    ]
  }
}
```

### 2. 初始化游戏

**请求**:
```
POST /api/initialize
```

**请求体**:
```json
{
  "background_type": "武侠江湖",
  "background_hint": "金庸风格的武侠世界",
  "context": "可选的上下文信息"
}
```

**响应**:
```json
{
  "status": "success",
  "message": "游戏初始化成功",
  "data": {
    "initial_attributes": {
      "智力": 5,
      "体质": 5,
      "魅力": 5,
      "财富": 5
    },
    "background_type": "武侠江湖",
    "background_setting": "这是一个充满侠义精神的武侠世界...",
    "game_state": {
      "background_type": "武侠江湖",
      "background_setting": "这是一个充满侠义精神的武侠世界...",
      "attribute_names": {
        "智力": "悟性",
        "体质": "武力",
        "魅力": "侠义",
        "财富": "财力"
      },
      "attributes": {
        "智力": 5,
        "体质": 5,
        "魅力": 5,
        "财富": 5
      },
      "age": 0,
      "current_stage": "幼年",
      "life_events": [],
      "game_over": false,
      "age_stages": [
        {"name": "幼年", "start_age": 0, "end_age": 10},
        {"name": "少年", "start_age": 11, "end_age": 16},
        {"name": "青年", "start_age": 17, "end_age": 30},
        {"name": "壮年", "start_age": 31, "end_age": 50},
        {"name": "老年", "start_age": 51, "end_age": 80}
      ],
      "life_origin": "你出生在一个江湖世家..."
    },
    "llm_response": "LLM的原始响应"
  }
}
```

### 3. 生成人生事件

**请求**:
```
POST /api/generate_life_event
```

**请求体**:
```json
{
  "game_state": {
    "background_type": "武侠江湖",
    "attributes": {
      "智力": 5,
      "体质": 5,
      "魅力": 5,
      "财富": 5
    },
    "age": 10,
    "current_stage": "幼年",
    "life_events": [],
    "game_over": false,
    "age_stages": [
      {"name": "幼年", "start_age": 0, "end_age": 10},
      {"name": "少年", "start_age": 11, "end_age": 16},
      {"name": "青年", "start_age": 17, "end_age": 30},
      {"name": "壮年", "start_age": 31, "end_age": 50},
      {"name": "老年", "start_age": 51, "end_age": 80}
    ]
  },
  "context": "可选的上下文信息"
}
```

**响应**:
```json
{
  "status": "success",
  "message": "事件生成成功",
  "data": {
    "event": {
      "description": "你在山间小路上遇到一位受伤的老者，他似乎是一位武林前辈。",
      "age": 10
    },
    "game_state": {
      "background_type": "武侠江湖",
      "attributes": {
        "智力": 5,
        "体质": 5,
        "魅力": 5,
        "财富": 5
      },
      "age": 10,
      "current_stage": "幼年",
      "life_events": [],
      "game_over": false,
      "current_event": {
        "description": "你在山间小路上遇到一位受伤的老者，他似乎是一位武林前辈。",
        "age": 10
      }
    },
    "llm_response": "LLM的原始响应"
  }
}
```

### 4. 生成可选操作

**请求**:
```
POST /api/generate_options
```

**请求体**:
```json
{
  "game_state": {
    "background_type": "武侠江湖",
    "attributes": {
      "智力": 5,
      "体质": 5,
      "魅力": 5,
      "财富": 5
    },
    "age": 10,
    "current_stage": "幼年",
    "life_events": [],
    "game_over": false,
    "current_event": {
      "description": "你在山间小路上遇到一位受伤的老者，他似乎是一位武林前辈。",
      "age": 10
    }
  },
  "context": "可选的上下文信息"
}
```

**响应**:
```json
{
  "status": "success",
  "message": "选项生成成功",
  "data": {
    "options": [
      {
        "description": "上前询问老者的伤势，并尝试帮助他",
        "attribute_changes": {
          "魅力": 1
        }
      },
      {
        "description": "观察四周是否有危险，谨慎接近",
        "attribute_changes": {
          "智力": 1
        }
      },
      {
        "description": "绕道而行，避免卷入江湖纷争",
        "attribute_changes": {}
      }
    ],
    "game_state": {
      "background_type": "武侠江湖",
      "attributes": {
        "智力": 5,
        "体质": 5,
        "魅力": 5,
        "财富": 5
      },
      "age": 10,
      "current_stage": "幼年",
      "life_events": [],
      "game_over": false,
      "current_event": {
        "description": "你在山间小路上遇到一位受伤的老者，他似乎是一位武林前辈。",
        "age": 10
      },
      "current_options": [
        {
          "description": "ahead询问老者的伤势，并尝试帮助他",
          "attribute_changes": {
            "魅力": 1
          }
        },
        {
          "description": "观察四周是否有危险，谨慎接近",
          "attribute_changes": {
            "智力": 1
          }
        },
        {
          "description": "绕道而行，避免卷入江湖纷争",
          "attribute_changes": {}
        }
      ]
    },
    "llm_response": "LLM的原始响应"
  }
}
```

### 5. 处理玩家选择

**请求**:
```
POST /api/process_choice
```

**请求体**:
```json
{
  "game_state": {
    "background_type": "武侠江湖",
    "attributes": {
      "智力": 5,
      "体质": 5,
      "魅力": 5,
      "财富": 5
    },
    "age": 10,
    "current_stage": "幼年",
    "life_events": [],
    "game_over": false,
    "current_event": {
      "description": "你在山间小路上遇到一位受伤的老者，他似乎是一位武林前辈。",
      "age": 10
    },
    "current_options": [
      {
        "description": "ahead询问老者的伤势，并尝试帮助他",
        "attribute_changes": {
          "魅力": 1
        }
      },
      {
        "description": "观察四周是否有危险，谨慎接近",
        "attribute_changes": {
          "智力": 1
        }
      },
      {
        "description": "绕道而行，避免卷入江湖纷争",
        "attribute_changes": {}
      }
    ]
  },
  "choice_index": 0,
  "context": "可选的上下文信息"
}
```

**响应**:
```json
{
  "status": "success",
  "message": "选择处理成功",
  "data": {
    "result": {
      "description": "你ahead询问老者的伤势，并尝试帮助他。老者感动于你的善良，告诉你他是华山派的长老，因为与敌对门派交手而受伤。他看出你天资聪颖，决定传授你一套基础剑法作为报答。",
      "attribute_changes": {
        "魅力": 1,
        "体质": 1
      }
    },
    "game_state": {
      "background_type": "武侠江湖",
      "attributes": {
        "智力": 5,
        "体质": 6,
        "魅力": 6,
        "财富": 5
      },
      "age": 12,
      "current_stage": "少年",
      "life_events": [
        {
          "age": 10,
          "event": "你在山间小路上遇到一位受伤的老者，他似乎是一位武林前辈。",
          "choice": "ahead询问老者的伤势，并尝试帮助他",
          "result": "你ahead询问老者的伤势，并尝试帮助他。老者感动于你的善良，告诉你他是华山派的长老，因为与敌对门派交手而受伤。他看出你天资聪颖，决定传授你一套基础剑法作为报答。"
        }
      ],
      "game_over": false
    },
    "llm_response": "LLM的原始响应"
  }
}
```

### 6. 生成人生总结

**请求**:
```
POST /api/life_summary
```

**请求体**:
```json
{
  "game_state": {
    "background_type": "武侠江湖",
    "attributes": {
      "智力": 8,
      "体质": 9,
      "魅力": 7,
      "财富": 6
    },
    "age": 80,
    "current_stage": "老年",
    "life_events": [
      // 生命事件列表
    ],
    "game_over": true
  },
  "context": "可选的上下文信息"
}
```

**响应**:
```json
{
  "status": "success",
  "message": "人生总结生成成功",
  "data": {
    "summary": {
      "content": "你一生行侠仗义，名震江湖。从华山派学艺开始，到创立自己的门派，再到最终成为武林盟主，你的一生充满了传奇色彩...",
      "score": 85
    },
    "game_state": {
      // 游戏状态
    },
    "llm_response": "LLM的原始响应"
  }
}
```

## 自定义开发

### 添加新的背景类型

在 `config/llm_config.py` 中修改 `BACKGROUND_TYPES` 列表，添加新的背景类型。同时，可以为新背景类型添加对应的属性名称映射和年龄阶段配置。

### 自定义提示词

修改 `config/llm_config.py` 中的 `SYSTEM_PROMPTS` 字典，调整各个阶段的提示词模板。

## 注意事项

1. 确保LLM API配置正确
2. 服务器需要稳定的网络连接
3. 服务器采用完全无状态设计，所有游戏状态由客户端维护
4. 多客户端可以同时连接服务器，互不影响
5. 客户端负责保存和传递完整的游戏状态，服务器不存储任何会话信息
