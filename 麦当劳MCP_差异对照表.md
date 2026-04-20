# 麦当劳MCP差异对照表

**文档来源**: [麦当劳MCP平台文档](https://open.mcd.cn/mcp/doc?spm=a2ty02.30260277.0.0.3e8874a1WKo5uV#2-%E5%BF%AB%E9%80%9F%E5%BC%80%E5%A7%8B)  
**对比时间**: 2026-04-16  
**对比对象**: 麦当劳真实MCP vs 我们现有虚拟MCP

## 📋 核心点餐工具对比（优先级高）

### 1. query-nearby-stores（查询附近可用门店）
| 对比项 | 麦当劳真实接口 | 我们现有接口 | 修正方向 |
|--------|----------------|--------------|----------|
| **工具名** | `query-nearby-stores` (kebab-case) | `query_nearby_stores` (snake_case) | 改为kebab-case |
| **参数** | `searchType` (必填，1=收藏，2=位置搜索)<br>`beType` (必填，默认1=到店)<br>`city` (searchType=2时必填)<br>`keyword` (searchType=2时必填) | `latitude`<br>`longitude`<br>`radius_km` | 完全重构参数 |
| **返回结构** | ```json<br>{<br>  "success": true,<br>  "code": 200,<br>  "message": "请求成功",<br>  "datetime": "2026-02-09 14:44:29",<br>  "traceId": "...",<br>  "data": [<br>    {<br>      "storeCode": "1",<br>      "storeName": "xxxx",<br>      "beCode": "",<br>      "address": "",<br>      "distance": ""<br>    }<br>  ]<br>}<br>``` | ```json<br>{<br>  "success": true,<br>  "data": {...},<br>  "error": null<br>}<br>``` | 统一返回格式 |

### 2. query-meals（查询当前可售卖的餐品列表）
| 对比项 | 麦当劳真实接口 | 我们现有接口 | 修正方向 |
|--------|----------------|--------------|----------|
| **工具名** | `query-meals` | `query_meals` | 改为kebab-case |
| **参数** | `storeCode` (必填)<br>`beCode`<br>`orderType` (必填，1=到店，2=外送) | `store_code` | 新增beCode, orderType |
| **返回结构** | ```json<br>{<br>  "success": true,<br>  "code": 200,<br>  "message": "请求成功",<br>  "datetime": "...",<br>  "traceId": "...",<br>  "data": {<br>    "categories": [<br>      {<br>        "name": "人气热卖",<br>        "meals": [<br>          {"code": "9900008139", "tags": []}<br>        ],<br>        "daypart": 8<br>      }<br>    ],<br>    "meals": {<br>      "920215": {<br>        "name": "培根安格斯厚牛堡大套餐",<br>        "currentPrice": "55.5"<br>      }<br>    }<br>  }<br>}<br>``` | 现有返回结构不同 | 完全对齐 |

### 3. query-meal-detail（查询餐品详情）
| 对比项 | 麦当劳真实接口 | 我们现有接口 | 修正方向 |
|--------|----------------|--------------|----------|
| **工具名** | `query-meal-detail` | `query_meal_detail` | 改为kebab-case |
| **参数** | `code` (必填)<br>`storeCode`<br>`beCode`<br>`orderType` (必填) | `meal_code`<br>`store_code` | 参数名对齐 |
| **返回结构** | ```json<br>{<br>  "success": true,<br>  "code": 200,<br>  "message": "请求成功",<br>  "datetime": "...",<br>  "traceId": "...",<br>  "data": {<br>    "code": "9900008139",<br>    "price": "14",<br>    "rounds": [<br>      {<br>        "id": 1,<br>        "name": "汉堡包",<br>        "quantity": 1,<br>        "maxQuantity": 1,<br>        "minQuantity": 1,<br>        "choices": [<br>          {<br>            "code": "1000",<br>            "name": "汉堡包-pool1",<br>            "quantity": 1,<br>            "maxQuantity": -1<br>          }<br>        ]<br>      }<br>    ]<br>  }<br>}<br>``` | 现有返回结构不同 | 完全对齐 |

### 4. query-store-coupons（查询用户当前门店下可用的优惠券列表）
| 对比项 | 麦当劳真实接口 | 我们现有接口 | 修正方向 |
|--------|----------------|--------------|----------|
| **工具名** | `query-store-coupons` | 无 | 需要新增 |
| **参数** | `storeCode` (必填)<br>`beCode`<br>`orderType` (必填，1=到店，2=外送) | - | 完整实现 |
| **返回结构** | ```json<br>{<br>  "success": true,<br>  "code": 200,<br>  "message": "请求成功",<br>  "datetime": "...",<br>  "traceId": "...",<br>  "data": [<br>    {<br>      "title": "外送优惠券二次券",<br>      "couponId": "xxxxxxxxxx",<br>      "couponCode": "xxxxxx",<br>      "tradeDateTime": "2025-04-21 23:23:00-2026-07-01 23:59:59",<br>      "products": [<br>        {"productCode": "xxxxxxxxx", "productName": "甜蜜小食1+1"}<br>      ]<br>    }<br>  ]<br>}<br>``` | - | 完整实现 |

### 5. calculate-price（商品价格计算）
| 对比项 | 麦当劳真实接口 | 我们现有接口 | 修正方向 |
|--------|----------------|--------------|----------|
| **工具名** | `calculate-price` | `calculate_price` | 改为kebab-case |
| **参数** | `storeCode` (必填)<br>`beCode`<br>`orderType` (必填，1=到店，2=外送)<br>`items` (数组) | `store_code`<br>`user_id`<br>`items`<br>`coupon_ids` | 参数对齐，items结构需调整 |
| **items结构** | ```json<br>[<br>  {<br>    "productCode": "xxxxxxx",<br>    "quantity": 1,<br>    "couponId": "xxx",  // 可选<br>    "couponCode": "xxx"  // 可选<br>  }<br>]<br>``` | 现有结构不同 | 完全对齐 |
| **返回结构** | ```json<br>{<br>  "success": true,<br>  "code": 200,<br>  "message": "请求成功",<br>  "datetime": "...",<br>  "traceId": "...",<br>  "data": {<br>    "productOriginalPrice": 1600,<br>    "productPrice": 1600,<br>    "deliveryOriginalPrice": 600,<br>    "deliveryPrice": 600,<br>    "originalPrice": 2200,<br>    "discount": 0,<br>    "price": 2200,<br>    "productList": [...]<br>  }<br>}<br>``` | 现有返回结构不同 | 完全对齐 |

### 6. create-order（创建订单）
| 对比项 | 麦当劳真实接口 | 我们现有接口 | 修正方向 |
|--------|----------------|--------------|----------|
| **工具名** | `create-order` | `create_order` | 改为kebab-case |
| **参数** | `storeCode`<br>`beCode`<br>`addressId` (外送场景下必填)<br>`takeWayCode` (到店场景下必填)<br>`orderType` (必填，1=到店，2=外送)<br>`items` (数组) | `store_code`<br>`user_id`<br>`items`<br>`coupon_ids`<br>`delivery_address` | 参数对齐，场景区分 |
| **返回结构** | ```json<br>{<br>  "success": true,<br>  "code": 200,<br>  "message": "请求成功",<br>  "datetime": "...",<br>  "traceId": "...",<br>  "data": {<br>    "orderId": "1030938730000733964700499858",<br>    "payId": "11940981078137585664",<br>    "payH5Url": "https://...",<br>    "orderDetail": {...}<br>  }<br>}<br>``` | 现有返回结构不同 | 完全对齐 |

### 7. query-order（查询订单详情）
| 对比项 | 麦当劳真实接口 | 我们现有接口 | 修正方向 |
|--------|----------------|--------------|----------|
| **工具名** | `query-order` | `query_order` | 改为kebab-case |
| **参数** | `orderId` (必填) | `order_id` | 参数名对齐 |
| **返回结构** | ```json<br>{<br>  "success": true,<br>  "code": 200,<br>  "message": "请求成功",<br>  "datetime": "...",<br>  "traceId": "...",<br>  "data": {<br>    "orderId": "...",<br>    "orderStatus": "待支付",<br>    "storeName": "...",<br>    "orderProductList": [...]<br>  }<br>}<br>``` | 现有返回结构不同 | 完全对齐 |

### 8. available-coupons（麦麦省券列表查询）
| 对比项 | 麦当劳真实接口 | 我们现有接口 | 修正方向 |
|--------|----------------|--------------|----------|
| **工具名** | `available-coupons` | `available_coupons` | 改为kebab-case |
| **参数** | 无 | `user_id`<br>`store_code` | 移除参数 |
| **返回结构** | Markdown格式（非JSON） | JSON格式 | 改为Markdown格式 |

### 9. query-my-coupons（我的优惠券查询）
| 对比项 | 麦当劳真实接口 | 我们现有接口 | 修正方向 |
|--------|----------------|--------------|----------|
| **工具名** | `query-my-coupons` | 无 | 需要新增 |
| **参数** | 无 | - | 无参数 |
| **返回结构** | Markdown格式（非JSON） | - | 实现Markdown格式 |

## 🔍 其他相关工具（可选实现）

### 10. delivery-query-addresses（获取用户可配送地址列表）
- **参数**: `beType` (必填，2=麦乐送，6=团餐)
- **用途**: 外送场景下查询用户配送地址

### 11. delivery-create-address（新增配送地址）
- **参数**: `city`, `contactName`, `phone`, `address`, `addressDetail`, `beType`
- **用途**: 外送场景下新增配送地址

### 12. auto-bind-coupons（麦麦省一键领券）
- **参数**: 无
- **用途**: 自动领取所有可领优惠券

### 13. campaign-calendar（活动日历查询工具）
- **参数**: `specifiedDate` (可选，yyyy-MM-dd格式)
- **返回**: Markdown格式

## 📝 统一修正要点

### 1. 工具命名规范
- **麦当劳格式**: kebab-case (`query-nearby-stores`)
- **我们现有**: snake_case (`query_nearby_stores`)
- **修正**: 全部改为kebab-case

### 2. 参数命名规范
- **麦当劳格式**: camelCase (`storeCode`, `beCode`, `orderType`)
- **我们现有**: snake_case (`store_code`, `user_id`)
- **修正**: 参数名完全对齐麦当劳文档

### 3. 统一返回格式
```json
{
  "success": true|false,
  "code": 200|400|500,
  "message": "请求成功"|"错误描述",
  "datetime": "2026-04-16 18:45:30",
  "traceId": "uuid-string",
  "data": {...}  // 成功时返回数据
}
```

### 4. 场景区分
- **到店场景**: `orderType=1 && beCode=null`
- **外送场景**: `orderType=2 && beCode` 为 delivery-query-address 中的 beCode

## 🚀 实施建议

### 第一阶段（核心演示流程）
1. `query-nearby-stores` - 找门店
2. `query-meals` - 看菜单
3. `query-meal-detail` - 查看详情
4. `calculate-price` - 计算价格
5. `create-order` - 创建订单
6. `query-order` - 查询订单

### 第二阶段（完整功能）
7. `query-store-coupons` - 门店优惠券
8. `available-coupons` - 可领优惠券
9. `query-my-coupons` - 我的优惠券

### 第三阶段（高级功能）
10. 配送地址管理
11. 活动日历
12. 积分商城

---

**下一步**: 请检查此对照表，确认无误后，我将开始分步修正虚拟MCP和真实MCP包装函数。