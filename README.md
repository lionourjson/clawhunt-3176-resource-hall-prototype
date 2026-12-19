# 会员空间平台 · 资源大厅原型 (`pages/resource/list`)

本仓库为会员空间平台微信小程序端「资源大厅」（`pages/resource/list`）的可点击静态 HTML 原型、交互规范文档与自动化验收测试套件。

## 目录结构

- `index.html`：单页可点击原型（内联样式与脚本，支持 URL 参数与顶部画板控制栏切换状态）
- `docs/interaction_spec.md`：资源大厅完整交互规范与状态画板说明
- `screenshots/`：6 个关键状态画板的移动端视口（480×940）无头浏览器渲染截图及未认证跳转录屏
  - `supply_list.png`：已认证会员供给列表正常态
  - `unverified_mask.png`：未认证访客态（摘要脱敏为「认证后可见」）
  - `unverified_auth_redirect.gif` / `unverified_auth_redirect.mp4`：未认证状态下摘要显示「认证后可见」、点击资源卡跳转至「企业认证」页的完整交互录屏（约 12.6 秒，480×940）
  - `empty_category.png`：分类无资源空态（引导「发布第一条」）
  - `empty_search.png`：搜索无结果空态
  - `no_more.png`：到底提示（「没有更多了」）
  - `network_error.png`：网络异常重试态
- `tests/test_resource_hall.py`：对应 3 条验收标准的自动化测试

## AC2 交互录屏预览（未认证脱敏与跳转认证页）

![未认证状态点击资源卡跳转认证页录屏](screenshots/unverified_auth_redirect.gif)

- 动态 GIF：[screenshots/unverified_auth_redirect.gif](screenshots/unverified_auth_redirect.gif)
- MP4 视频：[screenshots/unverified_auth_redirect.mp4](screenshots/unverified_auth_redirect.mp4)

## 本地运行与预览

在项目根目录启动任意静态 HTTP 服务即可预览：

```bash
python -m http.server 8080
```

在浏览器中访问 `index.html`，可通过 URL 查询参数直接定位画板：

- 正常供给列表：`index.html?type=supply&verified=1&state=normal`
- 正常需求列表：`index.html?type=demand&verified=1&state=normal`
- 未认证访客态：`index.html?type=supply&verified=0&state=normal`
- 分类无资源空态：`index.html?type=supply&verified=1&state=empty_cat`
- 搜索无结果：`index.html?type=supply&verified=1&state=empty_search`
- 到底提示：`index.html?type=supply&verified=1&state=no_more`
- 网络异常：`index.html?type=supply&verified=1&state=network_error`

## 后端接口桩与对接点说明

原型阶段使用全虚构的 `MOCK_RESOURCES`（22 条企业供需样例，覆盖全部 7 个分类），后续联调需对接以下后端接口（均需遵守统一软删除与 `org_id` / `site_id` 隔离约定）：

1. `GET /api/v1/resources`：分页查询资源列表（参数：`type`, `category`, `industry`, `time_range`, `only_verified`, `keyword`, `page`, `page_size=10`），未认证用户由服务端脱敏摘要字段。
2. `POST /api/v1/resources`：发布新资源（校验会员认证状态）。
3. `POST /api/v1/resources/{id}/interest`：表达感兴趣并累加感兴趣企业计数。

## 测试执行与结果

运行命令：

```bash
python -m pytest -v
```

实际测试输出：

```text
collecting ... collected 4 items

tests/test_resource_hall.py::test_acceptance_1_categories_supply_demand_and_sample_count PASSED [ 25%]
tests/test_resource_hall.py::test_acceptance_2_unverified_mask_and_auth_redirect PASSED [ 50%]
tests/test_resource_hall.py::test_acceptance_3_four_state_frames_and_distinct_screenshots PASSED [ 75%]
tests/test_resource_hall.py::test_interaction_spec_exists PASSED         [100%]

============================== 4 passed in 0.10s ==============================
```
