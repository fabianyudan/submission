from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st

sns.set_theme(style="whitegrid")
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})

BASE_DIR = Path(__file__).parent
WEATHER_ORDER = ["Cerah", "Berkabut", "Hujan/Salju Ringan"]
SEASON_ORDER = ["Winter", "Spring", "Summer", "Fall"]
DAY_TYPES = ["Hari Kerja", "Akhir Pekan/Libur"]
TEMP_LABELS = ["Dingin (<10°C)", "Sejuk (10–20°C)", "Hangat (20–30°C)", "Panas (≥30°C)"]
TIME_LABELS = ["Dini Hari (00–05)", "Pagi (06–10)", "Siang (11–15)", "Sore (16–19)", "Malam (20–23)"]
PALETTE = {"Hari Kerja": "#1F77B4", "Akhir Pekan/Libur": "#E08E0B"}

st.set_page_config(page_title="Dashboard Bike Sharing", page_icon="🚲", layout="wide")


@st.cache_data
def load_data():
    day = pd.read_csv(BASE_DIR / "main_data.csv", parse_dates=["dteday"])
    hour = pd.read_csv(BASE_DIR / "main_data_hour.csv", parse_dates=["dteday"])
    # Kelompok suhu & waktu dibuat dengan aturan yang sama seperti di notebook
    day["temp_group"] = pd.cut(day["temp"], bins=[-np.inf, 10, 20, 30, np.inf], labels=TEMP_LABELS, right=False)
    hour["time_group"] = pd.cut(hour["hour"], bins=[0, 6, 11, 16, 20, 24], labels=TIME_LABELS, right=False)
    return day, hour


day_df, hour_df = load_data()

# ----------------------------------------------------------------- SIDEBAR
with st.sidebar:
    st.title("🚲 Bike Sharing")
    st.caption("Capital Bikeshare, Washington D.C. (2011–2012)")
    st.header("Filter Data")

    min_date = day_df["dteday"].min().date()
    max_date = day_df["dteday"].max().date()
    date_range = st.date_input("Rentang tanggal", value=(min_date, max_date), min_value=min_date, max_value=max_date)
    seasons = st.multiselect("Musim", SEASON_ORDER, default=SEASON_ORDER)
    day_types = st.multiselect("Jenis hari", DAY_TYPES, default=DAY_TYPES)

if not isinstance(date_range, (tuple, list)) or len(date_range) != 2:
    st.info("Pilih tanggal akhir pada rentang tanggal di sidebar untuk melanjutkan.")
    st.stop()

start_date, end_date = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])


def apply_filter(df):
    return df[
        df["dteday"].between(start_date, end_date)
        & df["season"].isin(seasons)
        & df["day_type"].isin(day_types)
    ]


day_f = apply_filter(day_df)
hour_f = apply_filter(hour_df)

st.title("Dashboard Analisis Bike Sharing 🚲")
st.write("Dashboard ini menjawab dua pertanyaan bisnis: pengaruh **cuaca & musim** terhadap penyewaan harian, "
         "serta **jam puncak** penyewaan pada hari kerja vs akhir pekan/libur.")

if day_f.empty or hour_f.empty:
    st.warning("Tidak ada data untuk kombinasi filter ini. Ubah filter di sidebar.")
    st.stop()

# ----------------------------------------------------------------- METRIC
weather_mean = day_f.groupby("weather")["cnt"].mean()
drop_text = "n/a"
if "Cerah" in weather_mean.index and "Hujan/Salju Ringan" in weather_mean.index:
    drop = (weather_mean["Hujan/Salju Ringan"] / weather_mean["Cerah"] - 1) * 100
    drop_text = f"{drop:.1f}%"

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total penyewaan", f"{day_f['cnt'].sum():,.0f}")
c2.metric("Rata-rata per hari", f"{day_f['cnt'].mean():,.0f}")
c3.metric("Pengguna registered", f"{day_f['registered'].sum() / day_f['cnt'].sum() * 100:.1f}%")
c4.metric("Hujan/salju ringan vs cerah", drop_text, help="Selisih rata-rata penyewaan harian saat hujan/salju ringan dibanding cuaca cerah (pada filter terpilih).")

st.divider()

tab1, tab2, tab3,  = st.tabs(["Q1: Cuaca & Musim", "Q2: Pola Per Jam", "Kesimpulan"])

# ----------------------------------------------------------------- Q1
with tab1:
    st.subheader("Berapa rata-rata penyewaan harian per cuaca dan musim?")
    weather_summary = day_f.groupby("weather")["cnt"].agg(["mean", "count"]).reindex(WEATHER_ORDER).dropna()

    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5), gridspec_kw={"width_ratios": [1, 1.15]})

    ax = axes[0]
    base = weather_summary["mean"].get("Cerah", np.nan)
    colors = ["#C8553D" if w == "Hujan/Salju Ringan" else "#9AA5B1" for w in weather_summary.index]
    bars = ax.bar(weather_summary.index, weather_summary["mean"], color=colors)
    for bar, w in zip(bars, weather_summary.index):
        label = f"{bar.get_height():,.0f}"
        if w != "Cerah" and not np.isnan(base):
            label += f"\n({(bar.get_height() / base - 1) * 100:+.1f}% vs cerah)"
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() * 1.01, label, ha="center", va="bottom", fontsize=10)
    ax.set_ylim(0, weather_summary["mean"].max() * 1.25)
    ax.grid(axis="x", visible=False)
    ax.set_title("Rata-rata penyewaan harian per kondisi cuaca", fontsize=12, loc="left")
    ax.set_xlabel("Kondisi cuaca")
    ax.set_ylabel("Rata-rata penyewaan per hari")

    pivot_mean = day_f.pivot_table(index="season", columns="weather", values="cnt", aggfunc="mean").reindex(
        index=[s for s in SEASON_ORDER if s in seasons], columns=WEATHER_ORDER)
    pivot_n = day_f.pivot_table(index="season", columns="weather", values="cnt", aggfunc="count").reindex(
        index=[s for s in SEASON_ORDER if s in seasons], columns=WEATHER_ORDER)
    annot = pivot_mean.copy().astype(object)
    for r in pivot_mean.index:
        for c in pivot_mean.columns:
            v, n = pivot_mean.loc[r, c], pivot_n.loc[r, c]
            annot.loc[r, c] = "-" if pd.isna(v) else f"{v:,.0f}\n(n={int(n)} hari)"
    sns.heatmap(pivot_mean, annot=annot, fmt="", cmap="Blues", linewidths=1, linecolor="white",
                cbar_kws={"label": "Rata-rata penyewaan per hari"}, ax=axes[1])
    axes[1].set_title("Rata-rata penyewaan harian per musim dan cuaca", fontsize=12, loc="left")
    axes[1].set_xlabel("Kondisi cuaca")
    axes[1].set_ylabel("Musim")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    st.markdown(
        f"**Insight:** pada filter terpilih, penurunan penyewaan saat hujan/salju ringan dibanding cuaca cerah adalah **{drop_text}**. "
        "Perhatikan nilai *n*: kombinasi musim dan cuaca dengan hari yang sedikit hanya indikatif."
    )
    st.caption("Sumber: Capital Bikeshare, Washington D.C., 2011–2012")

# ----------------------------------------------------------------- Q2
with tab2:
    st.subheader("Pukul berapa puncak penyewaan, dan berapa kontribusi registered vs casual?")
    year_options = sorted(hour_f["year"].unique())
    default_year = [2012] if 2012 in year_options else year_options
    years = st.multiselect("Tahun data per jam", year_options, default=default_year,
                           help="Pertanyaan bisnis 2 berfokus pada tahun 2012.")
    hour_y = hour_f[hour_f["year"].isin(years)]

    if hour_y.empty:
        st.warning("Tidak ada data per jam untuk pilihan ini.")
    else:
        profile = hour_y.groupby(["day_type", "hour"])[["cnt", "casual", "registered"]].mean()
        present_types = [d for d in DAY_TYPES if d in profile.index.get_level_values(0)]

        peaks = []
        for dt in present_types:
            prof = profile.loc[dt, "cnt"]
            if dt == "Hari Kerja":
                morning, evening = prof.loc[:11], prof.loc[12:]
                hrs = [int(h.idxmax()) for h in (morning, evening) if len(h) > 0]
            else:
                hrs = [int(prof.idxmax())]
            for h in hrs:
                r = profile.loc[(dt, h)]
                peaks.append({"Jenis hari": dt, "Jam": f"{h:02d}:00", "h": h,
                              "Rata-rata penyewaan/jam": round(r["cnt"], 1),
                              "Registered (%)": round(r["registered"] / r["cnt"] * 100, 1),
                              "Casual (%)": round(r["casual"] / r["cnt"] * 100, 1)})
        peak_df = pd.DataFrame(peaks)

        fig, axes = plt.subplots(1, 2, figsize=(15, 5.5), gridspec_kw={"width_ratios": [1.7, 1]})
        ax = axes[0]
        for dt in present_types:
            prof = profile.loc[dt, "cnt"]
            ax.plot(prof.index, prof.values, color=PALETTE[dt], linewidth=2.5, label=dt)
            for _, p in peak_df[peak_df["Jenis hari"] == dt].iterrows():
                ax.scatter(p["h"], prof.loc[p["h"]], color=PALETTE[dt], s=60, zorder=3)
                ax.annotate(f"{p['Jam']}\n({prof.loc[p['h']]:.0f})", (p["h"], prof.loc[p["h"]]),
                            textcoords="offset points", xytext=(0, 10), ha="center", fontsize=9, color=PALETTE[dt])
        ax.set_xticks(range(0, 24, 2))
        ax.set_ylim(0, profile["cnt"].max() * 1.2)
        ax.grid(axis="x", visible=False)
        ax.set_xlabel("Jam dalam sehari")
        ax.set_ylabel("Rata-rata penyewaan per jam")
        ax.set_title("Profil penyewaan per jam", fontsize=12, loc="left")
        ax.legend(frameon=False, loc="upper left")

        ax = axes[1]
        labels = [f"{r['Jenis hari']}\n{r['Jam']}" for _, r in peak_df.iterrows()]
        reg, cas = peak_df["Registered (%)"].values, peak_df["Casual (%)"].values
        y = np.arange(len(labels))
        ax.barh(y, reg, color="#1F77B4", label="Registered")
        ax.barh(y, cas, left=reg, color="#E08E0B", label="Casual")
        for i, (r_, c_) in enumerate(zip(reg, cas)):
            ax.text(r_ / 2, i, f"{r_:.1f}%", ha="center", va="center", color="white", fontweight="bold")
            if c_ >= 20:
                ax.text(r_ + c_ / 2, i, f"{c_:.1f}%", ha="center", va="center", color="white", fontweight="bold")
            else:
                ax.text(101, i, f"{c_:.1f}%", ha="left", va="center", color="#B26A00", fontweight="bold")
        ax.set_yticks(y)
        ax.set_yticklabels(labels)
        ax.invert_yaxis()
        ax.set_xlim(0, 112)
        ax.set_xticks([0, 20, 40, 60, 80, 100])
        ax.grid(axis="y", visible=False)
        ax.set_xlabel("Kontribusi pada jam puncak (%)")
        ax.set_title("Registered vs casual di jam puncak", fontsize=12, loc="left")
        ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, -0.3), ncol=2)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

        st.dataframe(peak_df.drop(columns="h"), hide_index=True, use_container_width=True)
        st.caption("Sumber: Capital Bikeshare, Washington D.C. (data per jam). Hari kerja: puncak pagi (00–11) dan sore (12–23); akhir pekan/libur: satu puncak.")
# ----------------------------------------------------------------- CONCLUSION
with tab3:
    st.subheader("Kesimpulan")
    st.markdown(
        """
**Pertanyaan 1 (2011–2012, semua data):** rata-rata penyewaan harian sekitar 4.877 (cerah), 4.036 (berkabut), dan 1.803 (hujan/salju ringan).
Hujan/salju ringan menurunkan penyewaan sekitar **63,0%** dibanding cuaca cerah. Musim dingin paling sepi, musim panas paling ramai.

**Pertanyaan 2 (2012):** hari kerja memiliki dua puncak, **08:00** (±605/jam, 96,0% registered) dan **17:00** (±656/jam, 89,4% registered).
Akhir pekan/libur memiliki satu puncak **13:00** (±459/jam) dengan porsi casual 35,5%.

**Rekomendasi action item**
- Siapkan promo atau insentif pada hari prakiraan hujan/berkabut dan di musim dingin.
- Jadwalkan perawatan besar saat hujan/salju ringan atau musim dingin; perawatan rutin di luar 07:00–09:00 dan 16:00–19:00.
- Pastikan ketersediaan sepeda di stasiun ramai sebelum jam puncak hari kerja (dataset tidak memiliki data lokasi stasiun).
- Tawarkan promo keanggotaan pada puncak akhir pekan 11:00–15:00 untuk mengonversi pengguna casual.""")
