import json, yfinance as yf, pandas as pd, os
from openpyxl import load_workbook
from openpyxl.formatting.rule import ColorScaleRule
from drive_bridge import upload_workbook

def main():
    with open("config.json") as f:
        config = json.load(f)
    
    sectors, folder = config["sectors"], config["output"]["folder"]
    from_date = "2022-01-01" 
    os.makedirs(folder, exist_ok=True)

    upload_errors = []
    for name, stocks in sectors.items():
        try:
            print(f"🔄 Syncing: {name}")
            path = os.path.join(folder, f"{name}.xlsx")
            
            # --- AUTO-FETCH NAMES ---
            name_map = {}
            for s in stocks:
                try:
                    ticker_info = yf.Ticker(s).info
                    # Get Long Name, fall back to Ticker if not found
                    name_map[s] = ticker_info.get('longName', s)
                except:
                    name_map[s] = s
            
            raw = yf.download(stocks, start=from_date, auto_adjust=True)
            data = raw['Close'] if isinstance(raw.columns, pd.MultiIndex) else raw['Close'].to_frame(name=stocks[0])
            data = data.ffill()

            with pd.ExcelWriter(path, engine="openpyxl") as writer:
                data.to_excel(writer, sheet_name="prices")
                (data.resample("ME").last().pct_change() * 100).sort_index(ascending=False).to_excel(writer, sheet_name="monthly_returns")
                (data.resample("QE").last().pct_change() * 100).sort_index(ascending=False).to_excel(writer, sheet_name="quarterly_returns")
                (data.pct_change(periods=252).dropna() * 100).to_excel(writer, sheet_name="rolling_12m")
                # Save the Auto-Fetched Names
                pd.Series(name_map).to_excel(writer, sheet_name="metadata")
            
            wb = load_workbook(path)
            rule = ColorScaleRule(start_type="num", start_value=-15, start_color="F8696B", mid_type="num", mid_value=0, mid_color="FFFFFF", end_type="num", end_value=15, end_color="63BE7B")
            for s in ["monthly_returns", "quarterly_returns"]:
                if s in wb.sheetnames: wb[s].conditional_formatting.add("B2:Z100", rule)
            wb.save(path)
            upload_workbook(path)
            print(f"✅ Success and Drive sync complete: {name}")
        except Exception as e:
            print(f"🚨 Error {name}: {e}")
            upload_errors.append(f"{name}: {e}")

    if upload_errors:
        raise RuntimeError("One or more sector updates failed: " + "; ".join(upload_errors))

if __name__ == "__main__": main()
