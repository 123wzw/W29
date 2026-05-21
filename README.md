# 十字路口交通流 3D 可视化

基于 Three.js 和元胞自动机（NaSch 模型）的十字路口交通流实时可视化系统。

## 项目结构

```
W29/
├── server.py          # Python 后端服务 - NaSch 模型 + WebSocket 服务器
├── index.html         # 前端 3D 可视化界面
├── requirements.txt   # Python 依赖
├── start_server.bat   # Windows 一键启动脚本
└── README.md          # 项目说明
```

## 技术栈

### 后端
- **Python 3.7+**
- **websockets**: WebSocket 服务器
- **asyncio**: 异步 I/O
- **NaSch 模型**: Nagel-Schreckenberg 元胞自动机交通流模型

### 前端
- **Three.js r128**: 3D 渲染引擎
- **OrbitControls**: 相机交互控制
- **WebSocket**: 实时数据通信

## 功能特性

### 后端模拟 (server.py)
- ✅ 基于 NaSch 元胞自动机的交通流模型
- ✅ 四条道路（东、西、南、北）的十字路口
- ✅ 智能红绿灯控制系统（带黄灯过渡）
- ✅ 车辆自动生成与移除
- ✅ 实时状态广播（10fps）
- ✅ 多客户端支持

### 前端可视化 (index.html)
- ✅ 3D 十字路口场景渲染
- ✅ 彩色立方体车辆（10种颜色）
- ✅ 实时车辆位置平滑动画
- ✅ 交通信号灯 3D 模型
- ✅ 多视角切换（斜视图、俯视图、侧视图）
- ✅ 鼠标交互控制（旋转、缩放、平移）
- ✅ 实时状态面板（车辆数、信号灯、运行时间）
- ✅ 自动重连机制
- ✅ 重置模拟功能

## 快速开始

### 方法一：一键启动（Windows）

1. 双击运行 `start_server.bat`
2. 等待依赖安装和服务器启动
3. 在浏览器中打开 `index.html`

### 方法二：手动启动

#### 1. 安装 Python 依赖
```bash
pip install -r requirements.txt
```

#### 2. 启动后端服务
```bash
python server.py
```

#### 3. 打开前端界面
直接在浏览器中打开 `index.html` 文件，或使用本地服务器：

```bash
# 使用 Python 内置服务器
python -m http.server 8000

# 然后访问 http://localhost:8000
```

## NaSch 模型说明

Nagel-Schreckenberg 模型是一种经典的元胞自动机交通流模型，包含四个核心步骤：

1. **加速**：所有未达到最大速度的车辆速度加 1
2. **减速**：根据前方车辆距离调整速度，避免碰撞
3. **随机减速**：以概率 p 随机减速 1（模拟驾驶员行为）
4. **移动**：车辆根据当前速度移动

### 模型参数
- 道路长度：40 个元胞
- 最大速度：5 个元胞/步
- 随机减速概率：0.3
- 车辆生成率：0.15/步
- 绿灯时长：25 步
- 黄灯时长：5 步
- 红灯时长：30 步

## 操作说明

### 界面控制
- **鼠标左键拖动**：旋转视角
- **鼠标滚轮**：缩放
- **鼠标右键拖动**：平移

### 按钮功能
- **🔄 重置模拟**：清空所有车辆，重新开始模拟
- **🎥 切换视角**：在三种预设视角间切换

## 数据协议

### 服务器 → 客户端
```json
{
  "cars": [
    {
      "id": 1,
      "x": -10.5,
      "z": 2.0,
      "color": "#e74c3c",
      "direction": "east",
      "velocity": 3
    }
  ],
  "traffic_lights": {
    "east_west": "green",
    "north_south": "red"
  },
  "time": 1716000000.0
}
```

### 客户端 → 服务器
```json
// 获取状态
{ "action": "get_state" }

// 重置模拟
{ "action": "reset" }
```

## 自定义配置

### 修改模拟参数（server.py）
```python
# 在 Intersection.__init__ 中修改
self.road_length = 40           # 道路长度
self.max_velocity = 5            # 最大速度
self.spawn_rate = 0.15           # 车辆生成率
self.traffic_light_duration = 30 # 信号灯周期
```

### 修改可视化参数（index.html）
```javascript
// 在 TrafficVisualization 构造函数中修改
this.ROAD_LENGTH = 40;    // 道路长度
this.ROAD_WIDTH = 4;      // 道路宽度
this.CAR_SIZE = 0.8;      // 车辆大小
```

## 常见问题

### Q: 连接不上服务器？
A: 确保已启动 `server.py`，并检查端口 8765 未被占用。

### Q: 前端显示空白？
A: 检查浏览器控制台是否有错误，确保能访问 CDN 上的 Three.js 资源。

### Q: 车辆不动？
A: 检查 WebSocket 连接状态，确保服务器正在运行。

## 系统要求

- Python 3.7+
- 支持 WebGL 的现代浏览器（Chrome, Firefox, Edge, Safari）
- 至少 2GB RAM
- 建议使用独立显卡获得最佳渲染效果

## 许可证

MIT License
