// 服务器API地址
// 根据当前页面的主机名自动调整API URL
const API_HOST = window.location.hostname === 'localhost' ? '127.0.0.1' : window.location.hostname;
const API_URL = `http://${API_HOST}:9998/api`;
console.log(`API URL设置为: ${API_URL}`);

// 游戏状态
let gameState = null;
let selectedBackgroundType = null;
let selectedBackgroundCard = null;
let selectedOptionIndex = null; // 保存当前选中的选项索引

// DOM元素
const screens = {
    start: document.getElementById('start-screen'),
    backgroundSelect: document.getElementById('background-select-screen'),
    mainGame: document.getElementById('main-game-screen'),
    summary: document.getElementById('summary-screen')
};

const elements = {
    backgroundTypes: document.getElementById('background-types'),
    customBackgroundForm: document.getElementById('custom-background-form'),
    backgroundName: document.getElementById('background-name'),
    backgroundHint: document.getElementById('background-hint'),
    currentAge: document.getElementById('current-age'),
    currentStage: document.getElementById('current-stage'),
    attributesContainer: document.getElementById('attributes-container'),
    eventDescription: document.getElementById('event-description'),
    optionsList: document.getElementById('options-list'),
    resultDescription: document.getElementById('result-description'),
    attributeChanges: document.getElementById('attribute-changes'),
    lifeSummary: document.getElementById('life-summary'),
    finalScore: document.getElementById('final-score'),
    loadingOverlay: document.getElementById('loading-overlay')
};

// 按钮事件监听
document.getElementById('new-game-btn').addEventListener('click', () => {
    showScreen('backgroundSelect');
    loadBackgroundTypes();
});

document.getElementById('load-game-btn').addEventListener('click', loadGame);
document.getElementById('random-background-btn').addEventListener('click', selectRandomBackground);
document.getElementById('custom-background-btn').addEventListener('click', toggleCustomBackgroundForm);
document.getElementById('confirm-background-btn').addEventListener('click', startGame);
document.getElementById('back-to-start-btn').addEventListener('click', () => showScreen('start'));
document.getElementById('generate-event-btn').addEventListener('click', handleGenerateEventClick);
document.getElementById('continue-btn').addEventListener('click', handleContinueClick);
document.getElementById('save-game-btn').addEventListener('click', saveGame);
document.getElementById('exit-game-btn').addEventListener('click', () => {
    if (confirm('确定要退出游戏吗？当前进度将会丢失。')) {
        showScreen('start');
    }
});
document.getElementById('restart-game-btn').addEventListener('click', () => showScreen('start'));

// 处理生成事件按钮点击
function handleGenerateEventClick() {
    const generateEventBtn = document.getElementById('generate-event-btn');
    
    // 无论按钮文本是什么，都生成新事件
    generateLifeEvent();
    
    // 生成事件后，按钮文本变为"重新生成"
    generateEventBtn.textContent = '重新生成';
    
    // 显示继续按钮
    document.getElementById('continue-btn').classList.remove('hidden');
}

// 处理继续按钮点击
function handleContinueClick() {
    // 重置生成事件按钮文本
    document.getElementById('generate-event-btn').textContent = '生成事件';
    // 隐藏继续按钮
    document.getElementById('continue-btn').classList.add('hidden');
    // 清空选项列表
    elements.optionsList.innerHTML = '';
    // 清除当前事件和选项，确保生成新事件时不会有旧的选项
    if (gameState) {
        // 保存当前事件到历史记录中（如果需要）
        if (gameState.current_event) {
            if (!gameState.event_history) {
                gameState.event_history = [];
            }
            gameState.event_history.push(gameState.current_event);
        }
        // 清除当前事件和选项
        delete gameState.current_event;
        delete gameState.current_options;
    }
    // 生成新事件
    generateLifeEvent();
}

// 显示指定的游戏界面
function showScreen(screenName) {
    Object.keys(screens).forEach(key => {
        screens[key].classList.remove('active');
    });
    screens[screenName].classList.add('active');
}

// 显示/隐藏加载提示
function toggleLoading(show) {
    elements.loadingOverlay.classList.toggle('hidden', !show);
}

// 加载背景类型
async function loadBackgroundTypes() {
    toggleLoading(true);
    try {
        console.log(`正在请求API: ${API_URL}/background_types`);
        const response = await fetch(`${API_URL}/background_types`, {
            method: 'GET',
            headers: {
                'Accept': 'application/json',
                'Content-Type': 'application/json'
            },
            mode: 'cors' // 明确指定使用CORS
        });
        
        console.log('收到响应:', response);
        
        if (!response.ok) {
            throw new Error(`HTTP错误! 状态: ${response.status}`);
        }
        
        const data = await response.json();
        console.log('解析的数据:', data);
        
        if (data.status === 'success') {
            const backgroundTypes = data.data.background_types;
            renderBackgroundTypes(backgroundTypes);
        } else {
            alert(`加载背景类型失败: ${data.message}`);
        }
    } catch (error) {
        console.error('加载背景类型出错:', error);
        alert(`无法连接到服务器，请确保服务器正在运行。\n错误详情: ${error.message}`);
    } finally {
        toggleLoading(false);
    }
}

// 渲染背景类型选项
function renderBackgroundTypes(backgroundTypes) {
    elements.backgroundTypes.innerHTML = '';
    
    backgroundTypes.forEach(type => {
        const card = document.createElement('div');
        card.className = 'background-card';
        card.dataset.type = type;
        
        card.innerHTML = `
            <h3>${type}</h3>
            <p>选择${type}背景开始你的人生</p>
        `;
        
        card.addEventListener('click', () => selectBackgroundType(card, type));
        elements.backgroundTypes.appendChild(card);
    });
}

// 选择背景类型
function selectBackgroundType(card, type) {
    if (selectedBackgroundCard) {
        selectedBackgroundCard.classList.remove('selected');
    }
    
    card.classList.add('selected');
    selectedBackgroundCard = card;
    selectedBackgroundType = type;
    elements.customBackgroundForm.classList.add('hidden');
}

// 随机选择背景
function selectRandomBackground() {
    const backgroundCards = elements.backgroundTypes.querySelectorAll('.background-card');
    if (backgroundCards.length > 0) {
        const randomIndex = Math.floor(Math.random() * backgroundCards.length);
        const randomCard = backgroundCards[randomIndex];
        selectBackgroundType(randomCard, randomCard.dataset.type);
    }
}

// 切换自定义背景表单
function toggleCustomBackgroundForm() {
    elements.customBackgroundForm.classList.toggle('hidden');
    if (selectedBackgroundCard) {
        selectedBackgroundCard.classList.remove('selected');
        selectedBackgroundCard = null;
    }
    selectedBackgroundType = null;
}

// 开始游戏
async function startGame() {
    let backgroundType = selectedBackgroundType;
    let backgroundHint = null;
    
    // 检查是否使用自定义背景
    if (!backgroundType && !elements.customBackgroundForm.classList.contains('hidden')) {
        backgroundType = elements.backgroundName.value.trim();
        backgroundHint = elements.backgroundHint.value.trim();
        
        if (!backgroundType) {
            alert('请输入背景名称');
            return;
        }
    }
    
    if (!backgroundType) {
        alert('请选择一个背景类型或创建自定义背景');
        return;
    }
    
    toggleLoading(true);
    try {
        const response = await fetch(`${API_URL}/initialize`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                background_type: backgroundType,
                background_hint: backgroundHint,
                context: '请生成一个有趣的初始人生'
            })
        });
        
        const data = await response.json();
        
        if (data.status === 'success') {
            gameState = data.data.game_state;
            
            // 显示背景设定和人生起点
            alert(`【背景设定】\n${data.data.background_setting}\n\n【人生起点】\n${data.data.llm_response}`);
            
            // 更新界面
            updateGameUI();
            showScreen('mainGame');
        } else {
            alert(`游戏初始化失败: ${data.message}`);
        }
    } catch (error) {
        console.error('游戏初始化出错:', error);
        alert('无法连接到服务器，请确保服务器正在运行。');
    } finally {
        toggleLoading(false);
    }
}

// 更新游戏界面
function updateGameUI(keepResults = false, updateAttrs = true) {
    if (!gameState) return;
    
    // 更新年龄和阶段
    elements.currentAge.textContent = gameState.age;
    elements.currentStage.textContent = `(${gameState.current_stage})`;
    
    // 更新属性（如果需要）
    if (updateAttrs) {
        updateAttributes();
    }
    
    // 清空事件和结果（除非指定保留结果）
    if (!gameState.current_event) {
        elements.eventDescription.textContent = '点击"生成事件"按钮开始你的人生旅程';
        elements.optionsList.innerHTML = '';
    }
    
    if (!keepResults) {
        elements.resultDescription.textContent = '';
        elements.attributeChanges.innerHTML = '';
    } else if (gameState.current_options && gameState.current_options.length > 0 && elements.optionsList.children.length === 0) {
        // 如果需要保留结果，且有选项但选项列表为空，重新渲染选项
        renderOptions(gameState.current_options);
    }
}

// 更新属性面板
function updateAttributes() {
    elements.attributesContainer.innerHTML = '';
    
    const attributes = gameState.attributes;
    const attributeNames = gameState.attribute_names || {};
    
    Object.keys(attributes).forEach(attr => {
        const value = attributes[attr];
        const displayName = attributeNames[attr] || attr;
        
        const attributeItem = document.createElement('div');
        attributeItem.className = 'attribute-item';
        
        attributeItem.innerHTML = `
            <div class="attribute-name">${displayName}</div>
            <div class="attribute-bar">
                <div class="attribute-fill" style="width: ${value * 10}%"></div>
            </div>
            <div class="attribute-value">${value}/10</div>
        `;
        
        elements.attributesContainer.appendChild(attributeItem);
    });
}

// 生成人生事件
async function generateLifeEvent() {
    if (!gameState) return;
    
    // 清空上一次的结果和选中状态
    elements.resultDescription.textContent = '';
    elements.attributeChanges.innerHTML = '';
    selectedOptionIndex = null; // 清除选中的选项索引
    
    // 清空选项列表
    elements.optionsList.innerHTML = '';
    
    // 隐藏继续按钮
    document.getElementById('continue-btn').classList.add('hidden');
    
    toggleLoading(true);
    try {
        const response = await fetch(`${API_URL}/generate_life_event`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                game_state: gameState,
                context: '请生成一个有趣且符合角色特点的生活事件'
            })
        });
        
        const data = await response.json();
        
        if (data.status === 'success') {
            gameState = data.data.game_state;
            
            // 尝试解析事件描述
            let eventDescription = data.data.event.description;
            try {
                // 尝试解析JSON格式的事件
                const jsonString = extractJsonString(eventDescription);
                if (jsonString) {
                    const eventJson = JSON.parse(jsonString);
                    if (eventJson.event_description) {
                        let formattedDescription = '';
                        
                        // 添加标题
                        if (eventJson.event_title) {
                            formattedDescription += `【${eventJson.event_title}】\n\n`;
                        }
                        
                        // 添加描述
                        formattedDescription += eventJson.event_description;
                        
                        // 检查是否关键事件
                        if (eventJson.is_critical) {
                            formattedDescription += '\n\n【关键事件】';
                        }
                        
                        // 检查玩家状态
                        if (eventJson.player_status && eventJson.player_status !== 'normal') {
                            formattedDescription += `\n\n【状态】: ${getPlayerStatusText(eventJson.player_status)}`;
                        }
                        
                        eventDescription = formattedDescription;
                    }
                }
            } catch (e) {
                console.error('解析事件JSON出错:', e);
                console.error('原始文本:', eventDescription);
                // 使用原始描述
            }
            
            // 显示事件
            elements.eventDescription.textContent = eventDescription;
            
            // 生成选项
            generateOptions();
        } else {
            alert(`生成事件失败: ${data.message}`);
        }
    } catch (error) {
        console.error('生成事件出错:', error);
        alert('无法连接到服务器，请确保服务器正在运行。');
    } finally {
        toggleLoading(false);
    }
}

// 清理JSON文本的辅助函数
function cleanJsonText(text) {
    if (!text) return '';
    
    // 移除JSON代码块
    text = text.replace(/```json\s*([\s\S]*?)\s*```/g, '');
    
    // 移除【事件结果】等标记后的JSON对象
    text = text.replace(/【[^】]*】\s*\n*\s*(\{[\s\S]*?\})/g, '');
    
    // 移除普通的JSON对象
    text = text.replace(/\{[\s\S]*?\}/g, '');
    
    // 移除多余的空行
    text = text.replace(/\n{3,}/g, '\n\n');
    
    // 移除前后空白
    text = text.trim();
    
    return text;
}

// 提取JSON字符串的辅助函数
function extractJsonString(text) {
    // 尝试多种方式提取JSON
    
    // 方法1: 查找完整的JSON对象 {...}
    const jsonRegex = /\{[\s\S]*?\}/g;
    const matches = text.match(jsonRegex);
    
    if (matches && matches.length > 0) {
        // 尝试每个匹配项，找到第一个有效的JSON
        for (const match of matches) {
            try {
                // 验证是否为有效JSON
                const parsed = JSON.parse(match);
                
                // 检查是否包含关键字段，以确保这是我们想要的JSON
                if (
                    // 事件JSON
                    (parsed.event_title && parsed.event_description) ||
                    // 结果JSON
                    (parsed.result_title && parsed.result_description) ||
                    // 总结JSON
                    (parsed.title && parsed.content && (parsed.achievements || parsed.regrets))
                ) {
                    return match;
                }
            } catch (e) {
                // 不是有效JSON，继续尝试下一个
                continue;
            }
        }
    }
    
    // 方法2: 查找```json ... ```格式
    const codeBlockRegex = /```json\s*([\s\S]*?)\s*```/;
    const codeBlockMatch = text.match(codeBlockRegex);
    
    if (codeBlockMatch && codeBlockMatch[1]) {
        try {
            // 验证是否为有效JSON
            JSON.parse(codeBlockMatch[1]);
            return codeBlockMatch[1];
        } catch (e) {
            // 不是有效JSON
        }
    }
    
    // 方法3: 查找【事件结果】或类似标记后的JSON
    const markerRegex = /【[^】]*】\s*\n*\s*(\{[\s\S]*?\})/;
    const markerMatch = text.match(markerRegex);
    
    if (markerMatch && markerMatch[1]) {
        try {
            // 验证是否为有效JSON
            JSON.parse(markerMatch[1]);
            return markerMatch[1];
        } catch (e) {
            // 不是有效JSON
        }
    }
    
    return null;
}

// 获取玩家状态文本
function getPlayerStatusText(status) {
    switch (status) {
        case 'injured': return '受伤';
        case 'dying': return '濒死';
        case 'dead': return '死亡';
        default: return '正常';
    }
}

// 生成可选操作
async function generateOptions() {
    if (!gameState || !gameState.current_event) return;
    
    toggleLoading(true);
    try {
        const response = await fetch(`${API_URL}/generate_options`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                game_state: gameState,
                context: '请生成多样化且有趣的选择'
            })
        });
        
        const data = await response.json();
        
        if (data.status === 'success') {
            gameState = data.data.game_state;
            
            // 显示选项
            renderOptions(data.data.options);
        } else {
            alert(`生成选项失败: ${data.message}`);
        }
    } catch (error) {
        console.error('生成选项出错:', error);
        alert('无法连接到服务器，请确保服务器正在运行。');
        
        // 生成默认选项
        const defaultOptions = [
            {description: "积极面对挑战", attribute_changes: {"体质": 1}},
            {description: "寻求他人帮助", attribute_changes: {"魅力": 1}},
            {description: "冷静分析情况", attribute_changes: {"智力": 1}}
        ];
        
        renderOptions(defaultOptions);
        gameState.current_options = defaultOptions;
    } finally {
        toggleLoading(false);
    }
}

// 渲染选项列表
function renderOptions(options) {
    elements.optionsList.innerHTML = '';
    
    options.forEach((option, index) => {
        const optionItem = document.createElement('div');
        optionItem.className = 'option-item';
        optionItem.dataset.index = index;
        
        // 如果是当前选中的选项，添加选中样式
        if (selectedOptionIndex === index) {
            optionItem.classList.add('selected');
        }
        
        // 构建选项HTML
        let optionHTML = '';
        
        // 添加标题（如果有）
        if (option.title) {
            optionHTML += `<div class="option-title">${index + 1}. ${option.title}</div>`;
        }
        
        // 添加描述
        optionHTML += `<div class="option-description">${option.title ? '' : (index + 1) + '. '}${option.description}</div>`;
        
        // 添加风险等级（如果有）
        if (option.risk_level) {
            const riskClass = {
                'low': 'risk-low',
                'medium': 'risk-medium',
                'high': 'risk-high'
            }[option.risk_level] || '';
            
            const riskText = {
                'low': '低风险',
                'medium': '中等风险',
                'high': '高风险'
            }[option.risk_level] || option.risk_level;
            
            optionHTML += `<div class="option-risk ${riskClass}">风险: ${riskText}</div>`;
        }
        
        // 添加潜在结果（如果有）
        if (option.potential_outcome) {
            optionHTML += `<div class="option-outcome">可能结果: ${option.potential_outcome}</div>`;
        }
        
        // 添加属性变化（如果有）
        if (option.attribute_changes && Object.keys(option.attribute_changes).length > 0) {
            const attributeNames = gameState.attribute_names || {};
            const changes = [];
            
            for (const [attr, change] of Object.entries(option.attribute_changes)) {
                const displayName = attributeNames[attr] || attr;
                changes.push(`${displayName} ${change > 0 ? '+' : ''}${change}`);
            }
            
            optionHTML += `<div class="option-effects">预期影响: ${changes.join(', ')}</div>`;
        }
        
        optionItem.innerHTML = optionHTML;
        
        // 添加点击事件，高亮选中的选项并处理选择
        optionItem.addEventListener('click', () => {
            // 移除其他选项的选中状态
            document.querySelectorAll('.option-item').forEach(item => {
                item.classList.remove('selected');
            });
            
            // 添加当前选项的选中状态
            optionItem.classList.add('selected');
            
            // 处理选择
            processChoice(index);
        });
        
        elements.optionsList.appendChild(optionItem);
    });
}

    // 处理玩家选择
    async function processChoice(choiceIndex) {
        if (!gameState || !gameState.current_options) return;
        
        // 保存当前选中的选项索引
        selectedOptionIndex = choiceIndex;
        
        toggleLoading(true);
        try {
            const response = await fetch(`${API_URL}/process_choice`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    game_state: gameState,
                    choice_index: choiceIndex,
                    context: '请生成详细的事件结果描述'
                })
            });
            
            const data = await response.json();
            
            if (data.status === 'success') {
                gameState = data.data.game_state;
                const result = data.data.result;
                
                // 构建结果显示文本
                let resultText = '';
                let attributeChanges = result.attribute_changes || {};
                
                // 添加标题
                if (result.title && result.title !== "事件结果") {
                    resultText += `【${result.title}】\n\n`;
                }
                
                // 处理描述
                let description = result.description || "";
                
                // 如果描述是空的或者包含JSON格式数据，尝试使用原始响应
                if (!description || description.trim().startsWith('{') || description.includes('"result_description"')) {
                    description = data.data.llm_response || description;
                }
                
                // 清理描述中的JSON和标记
                description = cleanJsonText(description);
                
                // 如果清理后描述为空，使用一个默认描述
                if (!description.trim()) {
                    description = "你的选择产生了一些影响...";
                }
                
                resultText += description;
                
                // 添加特殊成就
                if (result.special_achievement) {
                    resultText += `\n\n【特殊成就】: ${result.special_achievement}`;
                }
                
                // 添加玩家状态
                if (result.player_status && result.player_status !== 'normal') {
                    resultText += `\n\n【状态】: ${getPlayerStatusText(result.player_status)}`;
                }
                
                // 添加年龄增长信息
                if (result.age_increase) {
                    resultText += `\n\n时间流逝了${result.age_increase}年...`;
                }
                
                // 显示结果
                elements.resultDescription.textContent = resultText;
            
            // 显示属性变化
            renderAttributeChanges(attributeChanges);
            
            // 更新界面，保留结果显示和选项，同时更新属性面板
            updateGameUI(true, true);
            
            // 显示继续按钮
            document.getElementById('continue-btn').classList.remove('hidden');
            
            // 如果服务器返回了选中的选项索引，更新选中状态
            if (gameState.selected_option_index !== undefined) {
                selectedOptionIndex = gameState.selected_option_index;
                
                // 确保选项列表中的选项保持高亮
                const optionItems = document.querySelectorAll('.option-item');
                optionItems.forEach(item => {
                    item.classList.remove('selected');
                    if (parseInt(item.dataset.index) === selectedOptionIndex) {
                        item.classList.add('selected');
                    }
                });
            }
            
            // 检查游戏是否结束
            if (gameState.game_over) {
                setTimeout(() => generateLifeSummary(), 2000);
            }
        } else {
            alert(`处理选择失败: ${data.message}`);
        }
    } catch (error) {
        console.error('处理选择出错:', error);
        alert('无法连接到服务器，请确保服务器正在运行。');
    } finally {
        toggleLoading(false);
    }
}

// 渲染属性变化
function renderAttributeChanges(changes) {
    elements.attributeChanges.innerHTML = '';
    
    if (!changes || Object.keys(changes).length === 0) {
        return;
    }
    
    const attributeNames = gameState.attribute_names || {};
    
    for (const [attr, changeValue] of Object.entries(changes)) {
        // 处理可能的字符串格式，如 "+2" 或 "-1"
        let change = changeValue;
        if (typeof changeValue === 'string') {
            // 尝试提取数字
            const match = changeValue.match(/([+-]?\d+)/);
            if (match) {
                change = parseInt(match[1]);
            } else {
                // 如果无法解析，跳过此属性
                continue;
            }
        }
        
        const displayName = attributeNames[attr] || attr;
        const changeItem = document.createElement('span');
        changeItem.className = `attribute-change-item ${change > 0 ? 'attribute-increase' : change < 0 ? 'attribute-decrease' : ''}`;
        changeItem.textContent = `${displayName} ${change > 0 ? '+' : ''}${change}`;
        
        elements.attributeChanges.appendChild(changeItem);
    }
}

// 生成人生总结
async function generateLifeSummary() {
    if (!gameState || !gameState.game_over) return;
    
    toggleLoading(true);
    try {
        const response = await fetch(`${API_URL}/life_summary`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                game_state: gameState,
                context: '请生成一个感人且有深度的人生总结'
            })
        });
        
        const data = await response.json();
        
        if (data.status === 'success') {
            const summary = data.data.summary;
            
            // 构建总结HTML
            let summaryHTML = '';
            let finalScore = summary.score || 0;
            
            // 尝试解析JSON格式的总结
            try {
                const jsonString = extractJsonString(summary.content);
                if (jsonString) {
                    const summaryJson = JSON.parse(jsonString);
                    
                    // 添加标题
                    if (summaryJson.title) {
                        summaryHTML += `<h2>${summaryJson.title}</h2>`;
                    }
                    
                    // 添加内容
                    if (summaryJson.content) {
                        summaryHTML += `<p>${summaryJson.content}</p>`;
                    } else {
                        summaryHTML += `<p>${summary.content}</p>`;
                    }
                    
                    // 添加成就列表
                    if (summaryJson.achievements && summaryJson.achievements.length > 0) {
                        summaryHTML += '<div class="summary-section"><h3>人生成就</h3><ul>';
                        summaryJson.achievements.forEach(achievement => {
                            summaryHTML += `<li>${achievement}</li>`;
                        });
                        summaryHTML += '</ul></div>';
                    }
                    
                    // 添加遗憾列表
                    if (summaryJson.regrets && summaryJson.regrets.length > 0) {
                        summaryHTML += '<div class="summary-section"><h3>人生遗憾</h3><ul>';
                        summaryJson.regrets.forEach(regret => {
                            summaryHTML += `<li>${regret}</li>`;
                        });
                        summaryHTML += '</ul></div>';
                    }
                    
                    // 添加评语
                    if (summaryJson.evaluation) {
                        summaryHTML += `<div class="summary-evaluation"><h3>评语</h3><p>${summaryJson.evaluation}</p></div>`;
                    }
                    
                    // 使用JSON中的分数（如果有）
                    if (summaryJson.score !== undefined) {
                        finalScore = summaryJson.score;
                    }
                    
                    // 添加分数解释
                    if (summaryJson.score_explanation) {
                        summaryHTML += `<div class="score-explanation">${summaryJson.score_explanation}</div>`;
                    }
                } else {
                    // 使用原始内容
                    summaryHTML = `<p>${summary.content}</p>`;
                }
            } catch (e) {
                console.error('解析总结JSON出错:', e);
                console.error('原始文本:', summary.content);
                // 使用原始内容
                summaryHTML = `<p>${summary.content}</p>`;
            }
            
            // 显示总结
            elements.lifeSummary.innerHTML = summaryHTML;
            elements.finalScore.textContent = `最终评分: ${finalScore}/100`;
            
            // 显示总结界面
            showScreen('summary');
        } else {
            alert(`生成人生总结失败: ${data.message}`);
        }
    } catch (error) {
        console.error('生成人生总结出错:', error);
        alert('无法连接到服务器，请确保服务器正在运行。');
    } finally {
        toggleLoading(false);
    }
}

// 保存游戏
function saveGame() {
    if (!gameState) return;
    
    try {
        const saveData = JSON.stringify(gameState);
        localStorage.setItem('lifeRestart_saveGame', saveData);
        alert('游戏已保存');
    } catch (error) {
        console.error('保存游戏出错:', error);
        alert('保存游戏失败');
    }
}

// 加载游戏
function loadGame() {
    try {
        const saveData = localStorage.getItem('lifeRestart_saveGame');
        
        if (!saveData) {
            alert('没有找到游戏存档');
            return;
        }
        
        gameState = JSON.parse(saveData);
        updateGameUI();
        showScreen('mainGame');
        
        alert('游戏存档已加载');
    } catch (error) {
        console.error('加载游戏出错:', error);
        alert('加载游戏失败');
    }
}