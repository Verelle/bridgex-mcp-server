# 虚拟门店MCP Server - 兼容版

**完全兼容真实麦当劳MCP的Streamable HTTP协议的虚拟门店服务**

## 🎯 项目目标

为BridgeX项目提供虚拟门店MCP Server，用于：
1. **演示验证**：在Cherry Studio等MCP Client中演示完整点餐流程
2. **开发测试**：替代真实麦当劳MCP进行开发和测试
3. **保底方案**：作为真实MCP不可用时的备用方案
4. **云端部署**：支持阿里云函数计算部署，提供HTTP API服务

## 📋 核心特性

- ✅ **接口完全对齐**：工具参数、返回结构与麦当劳官方文档一致
- ✅ **统一返回格式**：`{success, code, message, datetime, traceId, data}`
- ✅ **kebab-case工具名**：`query-nearby-stores`（不是`query_nearby_stores`）
- ✅ **场景区分**：到店(`orderType=1`) vs 外送(`orderType=2`)
- ✅ **完整点餐流程**：找店→看菜单→查详情→算价格→下单→查订单
- ✅ **虚拟数据**：上海地区虚拟门店、菜单、订单数据
- ✅ **HTTP模式**：支持本地开发和云端部署（阿里云函数计算）
- ✅ **Streamable HTTP兼容**：完全兼容真实麦当劳MCP的流式HTTP协议

## 🚀 快速开始

### 1. 启动服务器
```bash
# 使用兼容版服务器（推荐，支持Streamable HTTP）
python server_corrected.py

# 或使用便捷启动脚本
run_compatible.bat

# 或替换原版工具后启动
python replace_with_corrected.py backup
python replace_with_corrected.py replace
python server_new.py
```

### 2. 测试服务器
```bash
# 健康检查
curl http://localhost:8000/health

# 查看已注册工具
curl http://localhost:8000/

# 查看协议信息
curl http://localhost:8000/protocol

# 测试流式端点
curl -X POST http://localhost:8000/stream \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"query-nearby-stores","arguments":{"searchType":1,"beType":1}}}'
```

### 3. 测试完整流程
```bash
# 启动服务器后，在新终端运行
python test_mcp_client.py --flow

# 测试Streamable HTTP兼容性
python test_streamable_http.py
```

## 🔧 协议兼容性

### Streamable HTTP支持
虚拟门店MCP Server现已完全兼容真实麦当劳MCP的Streamable HTTP协议：

- **标准JSON-RPC 2.0端点**：`/`（向后兼容）
- **流式HTTP端点**：`/stream`（支持分块传输编码）
- **分块传输编码**：自动检测`Transfer-Encoding: chunked`请求头
- **tools/call方法**：支持真实麦当劳MCP的标准调用方式
- **notifications/initialized**：正确的MCP握手流程

### 兼容模式
服务器自动检测请求类型：
1. 如果请求头包含`Transfer-Encoding: chunked`，则返回流式响应
2. 如果请求发送到`/stream`端点，强制使用流式模式
3. 其他情况使用标准JSON-RPC 2.0响应

## 📁 项目结构

```
temp_mcp_framework/
├── server_corrected.py          # 兼容版服务器（支持Streamable HTTP）
├── server_new.py                # 原版服务器
├── tools/                       # 工具模块
│   ├── stores_corrected.py      # 门店工具（query-nearby-stores, query-store-coupons）
│   ├── menu_corrected.py        # 菜单工具（query-meals, query-meal-detail）
│   ├── pricing_corrected.py     # 价格工具（calculate-price）
│   ├── orders_corrected.py      # 订单工具（create-order, query-order）
│   └── coupons_corrected.py     # 优惠券工具（available-coupons, query-my-coupons, auto-bind-coupons）
├── data/                        # 虚拟数据
│   ├── stores.json              # 门店数据
│   ├── menu.json                # 菜单数据
│   └── orders.json              # 订单数据（运行时生成）
├── test_corrected_tools.py      # 工具模块测试
├── test_mcp_client.py           # MCP客户端测试
├── test_streamable_http.py      # Streamable HTTP兼容性测试
├── replace_with_corrected.py    # 工具替换脚本
├── fc_entry.py                  # 阿里云函数计算入口点
├── requirements.txt             # Python依赖
├── run_compatible.bat           # 兼容版服务器启动脚本
└── *.md                         # 文档
```

## 🔧 已实现工具

### 点餐核心流程
1. **`query-nearby-stores`** - 查询附近门店
2. **`query-meals`** - 查询门店菜单
3. **`query-meal-detail`** - 查询餐品详情
4. **`query-store-coupons`** - 查询门店优惠券
5. **`calculate-price`** - 计算价格
6. **`create-order`** - 创建订单
7. **`query-order`** - 查询订单详情

### 优惠券管理
8. **`available-coupons`** - 查询可领优惠券（Markdown格式）
9. **`query-my-coupons`** - 查询我的优惠券（Markdown格式）
10. **`auto-bind-coupons`** - 一键领券

## 📊 接口规范

### 统一返回格式
```json
{
  "success": true,
  "code": 200,
  "message": "请求成功",
  "datetime": "2026-04-16 19:30:45",
  "traceId": "uuid-string",
  "data": {...}
}
```

### 状态码说明
- `200`：请求成功
- `400`：参数错误
- `404`：资源未找到
- `500`：服务器内部错误

### 参数命名规范
- **工具名**：kebab-case (`query-nearby-stores`)
- **参数名**：camelCase (`storeCode`, `orderType`)
- **场景参数**：`orderType=1`（到店），`orderType=2`（外送）

## 🧪 测试指南

### 单元测试
```bash
python test_corrected_tools.py
```

### 集成测试
```bash
# 先启动服务器
python server_corrected.py

# 在新终端运行测试
python test_mcp_client.py --flow          # 测试完整流程
python test_mcp_client.py --tool "query-nearby-stores" --params '{"searchType":1,"beType":1}'
```

### MCP握手测试
```bash
python test_mcp_client.py --handshake
```

## ☁️ 云端部署

### 阿里云函数计算
详细部署步骤请参考：[阿里云函数计算部署指南.md](./阿里云函数计算部署指南.md)

### 快速部署
1. 安装依赖：`pip install -r requirements.txt`
2. 打包代码：`zip -r virtual-mcp-server.zip .`
3. 上传到函数计算，配置HTTP触发器
4. 配置MCP Client使用函数URL

## 🔄 工具替换

### 备份原版工具
```bash
python replace_with_corrected.py backup
```

### 替换为修正版
```bash
python replace_with_corrected.py replace
```

### 恢复原版
```bash
python replace_with_corrected.py restore
```

## 📝 文档清单

- [麦当劳MCP差异对照表.md](./麦当劳MCP差异对照表.md) - 接口差异对比（待用户修正）
- [真实MCP包装函数修正清单.md](./真实MCP包装函数修正清单.md) - 真实MCP修正分析
- [快速测试指南.md](./快速测试指南.md) - 快速测试步骤
- [阿里云函数计算部署指南.md](./阿里云函数计算部署指南.md) - 云端部署指南

## 🤝 后续工作

### 优先级高
1. **用户修正对照表**：确保接口完全对齐麦当劳文档
2. **测试虚拟MCP**：验证修正版工具功能
3. **修正真实MCP包装函数**：更新`modelstudio-agent-starter/deploy_starter/mcp_client.py`

### 优先级中
4. **集成测试**：在Cherry Studio中测试完整流程
5. **性能优化**：添加缓存，优化响应时间
6. **错误处理**：完善错误码和错误信息

### 优先级低
7. **数据扩展**：增加更多虚拟门店和菜品
8. **监控告警**：添加健康检查和性能监控
9. **CI/CD**：自动化测试和部署

## 🐛 问题反馈

遇到问题请检查：
1. 服务器是否正常启动（端口8000）
2. 工具名是否正确（kebab-case）
3. 参数格式是否正确（camelCase）
4. 返回格式是否符合标准

## 📄 许可证

BridgeX项目内部使用