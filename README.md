# A股涨停复盘终端｜手机网页版部署包

## 你最终会得到什么
- 一个可通过网址访问的手机网页
- iPhone Safari 可“添加到主屏幕”，作为类似 App 的入口
- 首板、二板、三板及以上梯队与股票详情
- 分时、日K、周K、月K（实际可用范围受数据账号权限限制）

## 重要：行情真实性
本项目通过 Tushare Pro 服务端取数。`limit_list_d` 是日度涨跌停统计，不是盘中逐笔实时监控。页面自动刷新不会让日度接口变成实时行情。分钟K线权限以 Tushare 账号实际权限为准。没有配置 Token 时不会伪造行情。

## 手机上线步骤（推荐 Render）
你需要先在电脑或手机浏览器中完成一次云端部署；部署成功后，日常只需打开网址。

1. 将本 ZIP 解压。
2. 把整个项目文件夹上传到你自己的 GitHub 仓库。
3. 登录 Render，选择 New -> Blueprint，连接该 GitHub 仓库并部署。
4. Render 会读取 `render.yaml`。在服务的 Environment 中添加 `TUSHARE_TOKEN`，值填写你自己 Tushare Pro 的 Token。不要把 Token 写进 HTML 或公开仓库。
5. 等待部署完成，Render 会给你一个 `https://...onrender.com` 网址。
6. 用 iPhone Safari 打开这个网址。点底部“分享”->“添加到主屏幕”，以后就能像 App 一样点开。

## 本地运行（可选）
需要 Python 3.10+：
```bash
pip install -r requirements.txt
export TUSHARE_TOKEN="你的Token"
uvicorn server:app --host 127.0.0.1 --port 8000
```
Windows PowerShell：
```powershell
$env:TUSHARE_TOKEN="你的Token"
uvicorn server:app --host 127.0.0.1 --port 8000
```

## 安全与费用提醒
- 不要把 Tushare Token 发在聊天、截图或公开仓库里，只填到云服务商的环境变量设置中。
- Render 免费服务可能休眠，首次打开会等待唤醒；具体额度、休眠和费用以 Render 当前套餐为准。
- Tushare 数据接口的积分、权限与调用限制以其官方规则为准。
- 这个压缩包是可部署项目，不代表已经替你创建了公网网址；创建公网服务需要你登录并授权自己的 GitHub、云服务和行情数据账号。
