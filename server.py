import os
from datetime import datetime, timedelta
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import tushare as ts

TOKEN = os.getenv("TUSHARE_TOKEN", "").strip()
pro = ts.pro_api(TOKEN) if TOKEN else None

app = FastAPI(title="A股涨停复盘终端")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

def client():
    if pro is None:
        raise HTTPException(status_code=503, detail="未配置 TUSHARE_TOKEN。请设置 Tushare Pro Token 后重启服务。")
    return pro

@app.get("/api/limit-list")
def limit_list(date: str = Query(..., description="YYYY-MM-DD")):
    api = client()
    try:
        day = datetime.strptime(date, "%Y-%m-%d").strftime("%Y%m%d")
        df = api.limit_list_d(trade_date=day, limit_type="U",
            fields="trade_date,ts_code,name,industry,close,pct_chg,amount,float_mv,total_mv,turnover_ratio,fd_amount,first_time,last_time,open_times,up_stat,limit_times,limit")
        items = [] if df is None or df.empty else df.fillna("").to_dict(orient="records")
        for x in items:
            try: x["limit_times"] = int(float(x.get("limit_times") or 0))
            except (ValueError, TypeError): x["limit_times"] = 0
            try: x["open_times"] = int(float(x.get("open_times") or 0))
            except (ValueError, TypeError): x["open_times"] = 0
        first = sum(x["limit_times"] == 1 for x in items)
        second = sum(x["limit_times"] == 2 for x in items)
        higher = sum(x["limit_times"] >= 3 for x in items)
        return {"items": items, "summary": {"total": len(items), "first": first, "second": second, "higher": higher},
            "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "note": "数据来自 Tushare Pro limit_list_d（日度涨跌停统计）。该接口不是逐笔盘中实时监控；数据可用时间与权限以 Tushare 当前说明为准。"}
    except HTTPException: raise
    except Exception as e: raise HTTPException(status_code=502, detail=f"涨停列表获取失败：{e}")

@app.get("/api/kline")
def kline(code: str, period: str = "D", date: str = Query(...)):
    api = client()
    try:
        d = datetime.strptime(date, "%Y-%m-%d")
        end = d.strftime("%Y%m%d")
        if period == "1min":
            start = d.strftime("%Y-%m-%d") + " 09:00:00"
            finish = d.strftime("%Y-%m-%d") + " 15:05:00"
            df = ts.pro_bar(ts_code=code, start_date=start, end_date=finish, freq="1min")
        elif period in ("D", "W", "M"):
            start = (d - timedelta(days=365*5)).strftime("%Y%m%d")
            df = ts.pro_bar(ts_code=code, start_date=start, end_date=end, freq=period)
        else:
            raise HTTPException(status_code=400, detail="周期仅支持 1min、D、W、M")
        items = [] if df is None or df.empty else df.fillna("").to_dict(orient="records")
        if items and "trade_date" in items[0]:
            items.sort(key=lambda x: x.get("trade_date", ""))
        return {"items": items, "source": "Tushare Pro", "period": period}
    except HTTPException: raise
    except Exception as e: raise HTTPException(status_code=502, detail=f"K线获取失败：{e}")

app.mount("/", StaticFiles(directory=".", html=True), name="static")
