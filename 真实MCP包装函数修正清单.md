# 真实MCP包装函数修正清单

**文件位置**: `modelstudio-agent-starter/deploy_starter/mcp_client.py`
**分析时间**: 2026-04-16
**目标**: 将真实麦当劳MCP客户端包装函数与官方文档对齐

## 🔍 初步发现

### 1. 当前问题
- **工具命名**: 使用snake_case (`query_nearby_stores`) 而非 kebab-case (`query-nearby-stores`)
- **参数差异**: 参数名和结构与麦当劳官方文档不一致
- **返回结构**: 返回`ToolResponse`对象，但内部数据结构可能与麦当劳标准格式不一致

### 2. 文件结构
```python
class McpClient:
    # 初始化、握手、基础通信方法
    
    # 业务工具方法（需要修正的部分）
    def query_nearby_stores(latitude: float, longitude: float) -> ToolResponse:
        """查询附近门店 - 当前使用经纬度参数，错误"""
        
    def query_meals(store_code: str) -> ToolResponse:
        """查询门店菜单"""
        
    def query_meal_detail(meal_code: str, store_code: str = None) -> ToolResponse:
        """查询餐品详情"""
        
    def calculate_price(store_code: str, items: List[Dict], coupon_ids: List[str] = None) -> ToolResponse:
        """计算价格"""
        
    def create_order(store_code: str, user_id: str, items: List[Dict], ...) -> ToolResponse:
        """创建订单"""
        
    def query_order(order_id: str) -> ToolResponse:
        """查询订单"""
        
    def available_coupons(user_id: str, store_code: str = None) -> ToolResponse:
        """查询可领优惠券"""
```

## 📋 需要修正的方法清单

### 1. `query_nearby_stores`
**当前签名**: `def query_nearby_stores(latitude: float, longitude: float) -> ToolResponse:`
**麦当劳文档参数**: `searchType`, `beType`, `city`, `keyword`
**修正方向**:
1. 改名为`query_nearby_stores`（保持snake_case? 但MCP协议层需要kebab-case）
2. 修改参数为`searchType`, `beType`, `city`, `keyword`
3. 内部调用MCP方法`query-nearby-stores`

### 2. `query_meals`
**当前签名**: `def query_meals(store_code: str) -> ToolResponse:`
**麦当劳文档参数**: `storeCode`, `beCode`, `orderType`
**修正方向**:
1. 参数改为`storeCode`, `beCode`, `orderType`
2. 内部调用MCP方法`query-meals`

### 3. `query_meal_detail`
**当前签名**: `def query_meal_detail(meal_code: str, store_code: str = None) -> ToolResponse:`
**麦当劳文档参数**: `code`, `storeCode`, `beCode`, `orderType`
**修正方向**:
1. 参数改为`code`, `storeCode`, `beCode`, `orderType`
2. 内部调用MCP方法`query-meal-detail`

### 4. `calculate_price`
**当前签名**: `def calculate_price(store_code: str, items: List[Dict], coupon_ids: List[str] = None) -> ToolResponse:`
**麦当劳文档参数**: `storeCode`, `beCode`, `orderType`, `items`
**修正方向**:
1. 参数改为`storeCode`, `beCode`, `orderType`, `items`
2. `items`结构需符合麦当劳格式（含`productCode`, `quantity`, `couponId`, `couponCode`）
3. 内部调用MCP方法`calculate-price`

### 5. `create_order`
**当前签名**: `def create_order(store_code: str, user_id: str, items: List[Dict], ...) -> ToolResponse:`
**麦当劳文档参数**: `storeCode`, `beCode`, `addressId`, `takeWayCode`, `orderType`, `items`
**修正方向**:
1. 参数改为`storeCode`, `beCode`, `addressId`, `takeWayCode`, `orderType`, `items`
2. 区分到店(`orderType=1`)和外送(`orderType=2`)场景
3. 内部调用MCP方法`create-order`

### 6. `query_order`
**当前签名**: `def query_order(order_id: str) -> ToolResponse:`
**麦当劳文档参数**: `orderId`
**修正方向**:
1. 参数改为`orderId`
2. 内部调用MCP方法`query-order`

### 7. `available_coupons`
**当前签名**: `def available_coupons(user_id: str, store_code: str = None) -> ToolResponse:`
**麦当劳文档参数**: 无
**修正方向**:
1. 移除参数（无参数）
2. 内部调用MCP方法`available-coupons`

### 8. 需要新增的方法
- `query_store_coupons`（麦当劳: `query-store-coupons`）
- `query_my_coupons`（麦当劳: `query-my-coupons`）
- `auto_bind_coupons`（麦当劳: `auto-bind-coupons`）

## 🛠️ 修正策略

### 策略A：向后兼容（推荐）
1. **保留现有方法签名**，但修改内部实现
2. **添加新参数**时使用默认值，避免破坏现有调用
3. **内部转换**：将现有参数转换为麦当劳标准参数
4. **添加警告日志**，提示用户更新调用方式

**示例**：
```python
def query_nearby_stores(
    latitude: float = None, 
    longitude: float = None,
    searchType: int = 2,  # 新增参数
    beType: int = 1,      # 新增参数
    city: str = None,     # 新增参数
    keyword: str = None   # 新增参数
) -> ToolResponse:
    # 如果使用旧参数（latitude, longitude），转换为city和keyword
    # 调用真实的麦当劳MCP方法
```

### 策略B：完全重构
1. **直接修改方法签名**，与麦当劳文档完全一致
2. **更新所有调用方**（需要修改项目中的调用代码）
3. **风险更高**，但长期更清晰

## 📝 实施步骤建议

### 第一阶段：分析现有调用
1. 搜索项目中所有对`McpClient`方法的调用
2. 确定哪些参数被实际使用
3. 评估修改影响范围

### 第二阶段：逐步修正
1. **先修正`query_nearby_stores`**（差异最大，最紧急）
2. **然后修正核心点餐流程**：`query_meals` → `query_meal_detail` → `calculate_price` → `create_order` → `query_order`
3. **最后修正优惠券相关**：`available_coupons` → 新增方法

### 第三阶段：测试验证
1. 为每个修正的方法编写单元测试
2. 验证与真实麦当劳MCP Server的通信
3. 验证与虚拟MCP Server的兼容性

## 🔗 相关文件
- **麦当劳官方文档**: `https://open.mcd.cn/mcp/doc...`
- **差异对照表**: `麦当劳MCP_差异对照表.md`
- **虚拟MCP修正示例**: `tools/*_corrected.py`
- **项目调用分析**: 待进行

---

**下一步**: 需要先分析项目中`McpClient`的实际使用情况，再确定修正策略。