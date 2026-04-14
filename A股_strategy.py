import pandas as pd

#半导体
semi_list = ["sh.688981","sh.603501","sh.603986","sh.688008","sh.688256","sz.300474","sz.002371","sh.688120","sh.600584","sz.002156","sh.600460","sz.002049","sh.688012","sh.688396","sz.300671","sh.688630","sz.300623","sh.688041","sz.300053","sz.300411"]
#光伏
pv_list = ["sh.601012","sh.600438","sz.300274","sz.002518","sz.002459","sh.600732","sz.002129","sh.603806","sh.688598","sh.600151","sh.688390","sz.300316","sz.300393","sz.002015","sh.603995","sh.603688","sz.300118","sh.600537","sh.600905","sz.002610"]
#ai
ai_list = ["sh.603019","sh.688256","sh.688041","sz.000977","sh.601138","sz.300383","sh.600845","sz.000066","sz.000938","sz.000063","sz.300394","sz.300502","sz.300308","sh.603083","sz.300590","sz.300166","sz.002261","sh.688088","sz.002230","sh.601360"]
#有色金属
metal_list = ["sh.601899","sz.002466","sz.002460","sh.601600","sz.000878","sh.603993","sz.000831","sh.600111","sh.600392","sz.300818","sh.600971","sh.601168","sz.000792","sz.002738","sz.002128","sz.000758","sz.000630","sh.600019","sh.600143","sh.601958","sh.600547","sh.600489","sz.002155","sz.000603","sz.000975"]
#pcb
pcb_list = ["sz.300476","sz.002916","sz.002463","sh.600183","sh.603228","sz.002475","sz.002241","sh.601231","sz.002384","sz.002600","sh.600071","sh.600745","sz.300136","sz.300390","sz.300602","sh.603936","sz.002636","sz.002579","sz.002976","sh.605333"]
sector_dict = {
    "semiconductor": semi_list,
    "photovoltaic": pv_list,
    "ai": ai_list,
    "metals": metal_list,
    "pcb": pcb_list
}

df = pd.DataFrame({
    "stock_code": semi_list + pv_list + ai_list + metal_list + pcb_list,
    "industry": (
        ["半导体"] * len(semi_list) +
        ["光伏"] * len(pv_list) +
        ["AI科技"] * len(ai_list) +
        ["有色金属"] * len(metal_list) +
        ["电子元件"] * len(pcb_list)
    )
})

df.to_excel("stock_industry_list.xlsx", index=False)

# for sector, codes in sector_dict.items():
#     for code in codes:
#         ...
