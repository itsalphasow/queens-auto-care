import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="Queens Auto Care | Decision Support", layout="wide")
st.title("Queens Auto Care — Website Lead Conversion")
st.caption("Interactive pilot using the supplied eight-week website dataset.")
file = st.file_uploader("Upload Week 2_Practice_Dataset.xlsx", type=["xlsx"])
if file:
    df = pd.read_excel(file, sheet_name="Website Data")
else:
    st.info("Upload the assignment workbook to explore the live analysis.")
    st.stop()

df["Total Leads"] = df["Phone Clicks"] + df["Appointment Requests"]
df["Website Lead Rate"] = np.where(df["Sessions"] > 0, df["Total Leads"] / df["Sessions"], np.nan)
df["Date"] = pd.to_datetime(df["Date"])
sources = ["All"] + sorted(df["Traffic Source"].dropna().unique().tolist())
devices = ["All"] + sorted(df["Device Type"].dropna().unique().tolist())
c1,c2 = st.columns(2)
source = c1.selectbox("Traffic source", sources)
device = c2.selectbox("Device type", devices)
view = df.copy()
if source != "All": view = view[view["Traffic Source"] == source]
if device != "All": view = view[view["Device Type"] == device]
sessions = int(view["Sessions"].sum())
leads = int(view["Total Leads"].sum())
rate = leads / sessions if sessions else 0
a,b,c = st.columns(3)
a.metric("Sessions", f"{sessions:,}")
b.metric("Total leads", f"{leads:,}")
c.metric("Weighted lead rate", f"{rate:.1%}")
st.subheader("Weekly sessions and leads")
weekly = view.groupby("Date")[["Sessions","Total Leads"]].sum()
st.line_chart(weekly)
st.subheader("Traffic-source comparison")
by_source = df.groupby("Traffic Source").agg(Sessions=("Sessions","sum"), Leads=("Total Leads","sum"))
by_source["Lead rate"] = by_source["Leads"] / by_source["Sessions"]
st.dataframe(by_source.sort_values("Lead rate", ascending=False).style.format({"Lead rate":"{:.1%}"}), use_container_width=True)
st.subheader("Landing-page performance")
by_page = view.groupby("Landing Page").agg(Sessions=("Sessions","sum"), Leads=("Total Leads","sum"))
by_page["Lead rate"] = np.where(by_page["Sessions"]>0,by_page["Leads"]/by_page["Sessions"],np.nan)
st.dataframe(by_page.sort_values("Leads",ascending=False).style.format({"Lead rate":"{:.1%}"}),use_container_width=True)
st.subheader("Recommended next action")
social = by_source.loc["Facebook / Instagram"] if "Facebook / Instagram" in by_source.index else None
if source == "All" and social is not None:
    st.write("Review social campaign targeting and landing-page alignment: Facebook / Instagram delivered traffic but has a lower lead rate than other sources in this dataset.")
elif device == "Mobile":
    st.write("Audit the mobile booking journey, page speed, tap targets, and click-to-call visibility.")
else:
    st.write("Compare completed bookings and revenue by channel before changing marketing spend.")
st.caption("Leads are defined as Phone Clicks + Appointment Requests. This pilot uses aggregated activity data and does not establish causation or ROI.")
