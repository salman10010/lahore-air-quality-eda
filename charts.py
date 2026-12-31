"""Ten required visualizations. Each accepts the already-filtered dataframe."""
import base64
from io import BytesIO
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib import dates as mdates
import seaborn as sns
from filters import (SEASONS, WEEKDAYS, AQI_BANDS, AQI_COLORS, label, HEATMAP_COLUMNS, HEATMAP_LABELS)

INK="#142e3b"; TEAL="#137f80"; LIGHT="#dcebe8"; AMBER="#ce8b3b"; GREY="#5b717c"
PALETTE=["#126d75","#41989b","#d39447","#7f99a4"]
sns.set_theme(style="whitegrid", context="notebook", font_scale=.87)
plt.rcParams.update({"font.family":"DejaVu Sans","axes.titlesize":12,"axes.titleweight":"bold",
    "axes.labelsize":9,"xtick.labelsize":8,"ytick.labelsize":8,"axes.labelcolor":INK,
    "xtick.color":GREY,"ytick.color":GREY,"text.color":INK,"axes.edgecolor":"#dce4e7",
    "axes.spines.top":False,"axes.spines.right":False,"grid.color":"#e4ebee",
    "figure.facecolor":"white","axes.facecolor":"white","legend.fontsize":8})

def make(title, figsize=(7.0, 3.9)):
    fig,ax=plt.subplots(figsize=figsize, layout="constrained")
    ax.set_title(title, loc="left", pad=12)
    return fig,ax
def no_data(ax, message="No matching records"):
    ax.text(.5,.5,message,ha="center",va="center",transform=ax.transAxes,color=GREY,fontsize=11)
    ax.set_xticks([]);ax.set_yticks([]);ax.grid(False)
def time_axis(ax):
    loc=mdates.AutoDateLocator(minticks=3,maxticks=6)
    ax.xaxis.set_major_locator(loc); ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(loc))
def filtered_values(df, metric):
    return df[metric].dropna()
def pie_chart(df, metric):
    fig,ax=make("01  Air-quality category share")
    counts=df["aqi_band"].value_counts().reindex(AQI_BANDS+["Unknown"],fill_value=0)
    counts=counts[counts>0]
    if counts.empty: no_data(ax); return fig
    colors=[(AQI_COLORS[AQI_BANDS.index(c)] if c in AQI_BANDS else "#aab9c0") for c in counts.index]
    wedges,_,_=ax.pie(counts, colors=colors, startangle=90, counterclock=False,
        autopct=lambda p:f"{p:.0f}%" if p>=6 else "", pctdistance=.76,
        wedgeprops={"width":.45,"edgecolor":"white","linewidth":1})
    ax.text(0,0,f"{counts.sum():,}\nhours",ha="center",va="center",fontsize=10,fontweight="bold")
    ax.legend(wedges,[f"{k}: {v:,}" for k,v in counts.items()],loc="center left",bbox_to_anchor=(1,.5),frameon=False)
    ax.set_aspect("equal")
    return fig
def histogram(df, metric):
    fig,ax=make("02  Distribution of "+label(metric))
    v=filtered_values(df,metric)
    if v.empty:no_data(ax);return fig
    sns.histplot(v,bins=35,ax=ax,color=TEAL,edgecolor="white")
    ax.axvline(v.median(),color=AMBER,ls="--",lw=2,label=f"Median: {v.median():.1f}")
    ax.set(xlabel=label(metric),ylabel="Hourly records"); ax.legend(frameon=False)
    return fig
def line_chart(df, metric):
    fig,ax=make("03  Mean "+label(metric)+" over time")
    if df.empty or not df[metric].notna().any():no_data(ax);return fig
    span=(df["time"].max()-df["time"].min()).days
    freq="MS" if span>=90 else ("D" if span>=2 else "h")
    s=df.set_index("time")[metric].resample(freq).mean()
    ax.plot(s.index,s.values,color=TEAL,lw=2,marker="o" if len(s)<=40 else None,ms=3)
    agg={"MS":"Monthly","D":"Daily","h":"Hourly"}[freq]
    ax.set(xlabel=f"{agg} time period (PKT)",ylabel=label(metric));time_axis(ax)
    return fig
def bar_chart(df,metric):
    fig,ax=make("04  Seasonal comparison")
    s=df.groupby("season")[metric].mean().reindex(SEASONS).dropna()
    if s.empty:no_data(ax);return fig
    bars=ax.bar(s.index,s.values,color=[PALETTE[SEASONS.index(x)] for x in s.index],width=.6)
    ax.bar_label(bars,fmt="%.1f",padding=3,fontsize=8)
    ax.margins(y=.2);ax.set(xlabel="Season",ylabel="Mean "+label(metric))
    return fig
def scatter_plot(df,metric):
    fig,ax=make("05  Wind speed vs PM2.5")
    items=df[["wind_speed_10m","pm2_5","season"]].dropna()
    if items.empty:no_data(ax);return fig
    sample=items.sample(min(2500,len(items)),random_state=42)
    for season in SEASONS:
        sub=sample[sample.season==season]
        if len(sub):ax.scatter(sub.wind_speed_10m,sub.pm2_5,s=13,alpha=.45,color=PALETTE[SEASONS.index(season)],label=season,linewidths=0)
    r=items[["wind_speed_10m","pm2_5"]].corr().iloc[0,1]
    rtext=f"r = {r:.2f}" if np.isfinite(r) else "r unavailable"
    ax.set(xlabel="Wind speed (km/h)",ylabel="PM2.5 (µg/m³)")
    ax.text(.98,.97,f"{rtext} | n = {len(items):,}",ha="right",va="top",transform=ax.transAxes,fontsize=8,
            bbox={"facecolor":"white","edgecolor":"#dce4e7","alpha":.9,"pad":4})
    ax.legend(frameon=False,loc="upper right",bbox_to_anchor=(1,.88),ncol=2)
    return fig
def box_plot(df,metric):
    fig,ax=make("06  Seasonal spread and outliers")
    d=df[["season",metric]].dropna()
    order=[s for s in SEASONS if s in set(d["season"])]
    if d.empty:no_data(ax);return fig
    sns.boxplot(data=d,x="season",y=metric,order=order,hue="season",hue_order=order,
                palette={x:PALETTE[SEASONS.index(x)] for x in order},legend=False,ax=ax,fliersize=2)
    ax.set(xlabel="Season",ylabel=label(metric));return fig
def heatmap(df,metric):
    fig,ax=make("07  Pearson correlation matrix",(7.0,5.0))
    cols=[c for c in HEATMAP_COLUMNS if c in df and df[c].nunique()>1]
    if metric not in cols and metric in df and df[metric].nunique()>1:
        cols=cols[:9]+[metric]
    if len(cols)<2 or len(df)<2:no_data(ax,"At least two varying features are required");return fig
    corr=df[cols].corr().rename(index=lambda c:HEATMAP_LABELS.get(c,label(c)),columns=lambda c:HEATMAP_LABELS.get(c,label(c)))
    sns.heatmap(corr,ax=ax,cmap="vlag",vmin=-1,vmax=1,center=0,annot=True,fmt=".2f",
                annot_kws={"size":7},linewidths=.5,cbar_kws={"shrink":.8,"label":"Pearson r"})
    ax.tick_params(axis="x",rotation=45);ax.tick_params(axis="y",rotation=0)
    return fig
def area_chart(df,metric):
    fig,ax=make("08  Cumulative hours with US AQI > 150")
    if df.empty:no_data(ax);return fig
    s=df.assign(high=df.us_aqi.gt(150).astype(int)).set_index("time")["high"].resample("D").sum().cumsum()
    xx=mdates.date2num(s.index.to_pydatetime())
    ax.fill_between(xx,s.values,color=TEAL,alpha=.2);ax.plot(xx,s.values,color=TEAL,lw=2)
    ax.xaxis_date();time_axis(ax);ax.set(xlabel="Date (PKT)",ylabel="Cumulative selected hours")
    return fig
def count_plot(df,metric):
    fig,ax=make("09  Hourly record count by weekday")
    if df.empty:no_data(ax);return fig
    counts=df["weekday"].value_counts().reindex(WEEKDAYS,fill_value=0)
    bars=ax.bar([x[:3] for x in counts.index],counts.values,color="#4e9095",width=.65)
    ax.bar_label(bars,fmt="%d",padding=2,fontsize=8)
    ax.margins(y=.18);ax.set(xlabel="Day of week",ylabel="Hourly records")
    return fig
def violin_plot(df,metric):
    fig,ax=make("10  Distribution density by season")
    d=df[["season",metric]].dropna()
    order=[s for s in SEASONS if s in set(d["season"])]
    if d.empty:no_data(ax);return fig
    sns.violinplot(data=d,x="season",y=metric,order=order,hue="season",hue_order=order,
                   palette={s:PALETTE[SEASONS.index(s)] for s in order},legend=False,
                   cut=0,inner="quart",ax=ax)
    sparse=[s for s in order if d.loc[d.season==s,metric].nunique()<=1]
    if sparse:  # A KDE is undefined for constant groups; display actual points instead.
        for s in sparse:
            ax.scatter([order.index(s)]*len(d.loc[d.season==s]),d.loc[d.season==s,metric],
                       color=INK,s=15,alpha=.6)
    ax.set(xlabel="Season",ylabel=label(metric))
    return fig
CHARTS=[pie_chart,histogram,line_chart,bar_chart,scatter_plot,box_plot,heatmap,area_chart,count_plot,violin_plot]
CHART_NAMES=["pie","histogram","line","bar","scatter","box","heatmap","area","count","violin"]
def fig_png(fig):
    try:
        buf=BytesIO();fig.savefig(buf,format="png",dpi=115,bbox_inches="tight",pad_inches=.15)
        return buf.getvalue()
    finally:plt.close(fig)
def render_all(df,metric="pm2_5"):
    return {name:base64.b64encode(fig_png(fn(df,metric))).decode("ascii") for name,fn in zip(CHART_NAMES,CHARTS)}
