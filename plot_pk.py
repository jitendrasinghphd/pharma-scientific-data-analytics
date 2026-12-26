from evaluate_pk import ROOT
import pandas as pd
import matplotlib.pyplot as plt

r = pd.read_csv(ROOT / "predictions.csv")
s = pd.read_csv(ROOT / "metrics.csv").pivot(index="model", columns="split", values="MAE")
p = r.query("split == 'New participant'").groupby(["Subject", "model"]).error.apply(
    lambda x: x.abs().mean()).unstack()
delta = (p["Trees (all)"] - p["Time spline"]).sort_values()
ink, teal, rust = "#152c45", "#00776d", "#b44421"
plt.rcParams.update({"text.color": ink, "axes.labelcolor": ink, "xtick.color": ink,
                     "ytick.color": ink, "font.size": 11})
fig, (a,b) = plt.subplots(1,2,figsize=(12,5.8))
fig.subplots_adjust(left=.115,right=.96,top=.72,bottom=.19,wspace=.36)
fig.text(.045,.91,"The preferred model changes when participants are held out",size=20,weight="bold")
fig.text(.045,.84,"THEOPHYLLINE    /    12 participants    •    132 samples    •    Lower mean absolute error (MAE) is better",size=12)
for ax in (a,b):
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=7)
    ax.grid(axis="x",color="#e1e8ee")
    ax.set_axisbelow(True)
a.set_title("Average error by validation method",loc="left",weight="bold",pad=14)
for y,m,c in [(1,"Time spline",teal),(0,"Trees (all)",rust)]:
    x = s.loc[m,["Random rows","New participant"]].to_numpy()
    a.plot(x,[y,y],color=c,lw=2)
    for j,v in enumerate(x):
        a.scatter(v,y,s=100,edgecolors=c,facecolors=c if j else "white",lw=2,zorder=3)
        a.text(v,y+.13,f"{v:.3f}",ha="center",color=c,weight="bold")
        a.text(v,y-.18,["Rows","People"][j],ha="center",fontsize=10)
a.set(yticks=[0,1],yticklabels=["Trees +\nweight, dose","Time spline"],ylim=(-.55,1.55),
      xlim=(1.09,1.26),xlabel="MAE (mg/L)")
b.set_title("Error difference by held-out participant",loc="left",weight="bold",pad=14)
b.barh(range(12),delta,color=[teal if x>0 else rust for x in delta])
b.axvline(0,color=ink,lw=1)
b.set(yticks=range(12),yticklabels=delta.index,xlabel="Tree MAE minus spline MAE (mg/L)",ylabel="Participant")
fig.text(.045,.038,"Trees had lower error for 7 of 12 participants. Larger misses on participants 1 and 6 shifted the average toward the spline.",size=11)
fig.savefig(ROOT / "validation.png",dpi=160)
