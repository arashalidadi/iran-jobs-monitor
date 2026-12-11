"""داشبورد تحلیل لحظه‌ای — Iran Jobs Monitor

۵ نمودار انتخابی: Bar، Line، Pie، Donut، Scatter + کارت‌های KPI + جدول آخرین اگهی‌ها
اجرا:  python -m app.dashboard.app   ->   http://0.0.0.0:8050

داده هر بار مستقیماً از دیتابیس خوانده می‌شود (بدون کش میانی)؛ یعنی هر اگهی
جدیدی که اسکرپر ثبت کند، در رفرش بعدی داشبورد بلافاصله دیده می‌شود.
نمودارها فقط بر اساس رکوردهای تکمیل‌شده محاسبه می‌شوند (رکوردهای اسکلتی «؟»
که هنوز جزئیات نگرفته‌اند وارد نمودار نمی‌شوند تا با نامشخص مخدوش نگردند).
"""
import logging
from datetime import datetime, timedelta

import dash
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
from dash import Input, Output, dcc, dash_table, html
from sqlalchemy.orm import load_only

from app.database import SessionLocal
from app.models import JobPost, ScrapeRun
from config import DASH_HOST, DASH_PORT, DASH_REFRESH_SECONDS, TIMEZONE

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("dashboard")

FONT = "Vazirmatn, Tahoma, sans-serif"
TEMPLATE = "plotly_dark"
RTL = {"direction": "rtl", "fontFamily": FONT}

app = dash.Dash(
    __name__,
    external_stylesheets=[
        dbc.themes.DARKLY,
        "https://cdn.jsdelivr.net/gh/rastikerdar/vazirmatn@v33.003/Vazirmatn-font-face.css",
    ],
    title="ایران جاب مانیتور — داشبورد لحظه‌ای آگهی‌های شغلی",
    update_title=None,
)
server = app.server

app.layout = html.Div(
    [
        dcc.Interval(id="interval", interval=DASH_REFRESH_SECONDS * 1000, n_intervals=0),
        html.Div(id="main", style=RTL),
    ]
)


def _to_local(series: pd.Series) -> pd.Series:
    return (
        pd.to_datetime(series, utc=True, errors="coerce")
        .dt.tz_convert(TIMEZONE)
        .dt.tz_localize(None)
    )


def load_data():
    """خواندن تازه از دیتابیس در هر رفرش.

    ⚠ فقط ستون‌های لازم بارگذاری می‌شوند (load_only). ستون‌های سنگین
    (raw_json و description) هرگز خوانده نمی‌شوند؛ قبلاً db.query(JobPost).all()
    همهٔ JSON خام را در حافظه می‌ریخت و کانتینر با محدودیت ۱GB توسط OOM کشته
    می‌شد (RestartCount بالا و صفحهٔ خالی).
    """
    light_columns = (
        JobPost.id, JobPost.site, JobPost.title, JobPost.company_name,
        JobPost.city, JobPost.job_type, JobPost.work_mode,
        JobPost.experience_level, JobPost.category,
        JobPost.salary_min, JobPost.salary_max, JobPost.salary_text,
        JobPost.url, JobPost.first_seen_at, JobPost.posted_at,
    )
    with SessionLocal() as db:
        posts = db.query(JobPost).options(load_only(*light_columns)).all()
        run = db.query(ScrapeRun).order_by(ScrapeRun.started_at.desc()).first()
    if not posts:
        return pd.DataFrame(), None
    df = pd.DataFrame(
        [
            {
                "id": p.id,
                "site": p.site,
                "title": p.title,
                "is_skeleton": p.title == "؟",   # رکورد اسکلتی بک‌فیل — هنوز بدون جزئیات
                "company": p.company_name or "نامشخص",
                "city": p.city or "نامشخص",
                "job_type": p.job_type or "نامشخص",
                "work_mode": p.work_mode or "نامشخص",
                "experience": p.experience_level or "نامشخص",
                "category": p.category or "سایر",
                "salary_text": p.salary_text,
                "salary_mid": ((p.salary_min or 0) + (p.salary_max or 0)) / 2
                if (p.salary_min or p.salary_max)
                else None,
                "url": p.url,
                "first_seen": p.first_seen_at,
                "posted_at": p.posted_at,
            }
            for p in posts
        ]
    )
    df["first_seen_local"] = _to_local(df["first_seen"])
    df["date_used"] = _to_local(df["posted_at"]).fillna(df["first_seen_local"])
    return df, run


def _filled(df: pd.DataFrame) -> pd.DataFrame:
    """فقط رکوردهای تکمیل‌شده — نمودارها نباید با placeholderهای «؟» مخدوش شوند."""
    if "is_skeleton" in df.columns:
        d = df[~df["is_skeleton"]]
        if not d.empty:
            return d
    return df


def kpi_card(value, label):
    return dbc.Col(
        dbc.Card(
            dbc.CardBody(
                [html.H3(str(value), className="mb-1 text-info"), html.Small(label, className="text-muted")]
            ),
            className="shadow-sm h-100",
        ),
        width=6,
        md=2,
    )


def fig_bar_cities(df: pd.DataFrame):
    """نمودار ۱ — Bar: شهرهای پراگهی."""
    df = _filled(df)
    top = df["city"].value_counts().head(10)
    fig = px.bar(
        x=top.values,
        y=top.index,
        orientation="h",
        template=TEMPLATE,
        labels={"x": "تعداد اگهی", "y": "شهر"},
        color_discrete_sequence=["#4FC3F7"],
    )
    fig.update_layout(title="۱۰ شهر با بیشترین اگهی", yaxis={"autorange": "reversed"}, margin=dict(l=10, r=10, t=50, b=10))
    return fig


def fig_donut_experience(df: pd.DataFrame):
    """نمودار ۲ — Donut: توزیع سطح تجربه."""
    df = _filled(df)
    s = df["experience"].value_counts().head(8)
    fig = px.pie(values=s.values, names=s.index, hole=0.55, template=TEMPLATE)
    fig.update_layout(title="توزیع سطح تجربه موردنیاز", margin=dict(l=10, r=10, t=50, b=10))
    fig.update_traces(textinfo="percent+label", textposition="inside")
    return fig


def fig_line_trend(df: pd.DataFrame):
    """نمودار ۳ — Line: روند روزانه اگهی‌ها در ۳۰ روز اخیر."""
    df = _filled(df)
    today = datetime.now().date()
    start = today - timedelta(days=30)
    d = df.dropna(subset=["date_used"]).copy()
    d["day"] = d["date_used"].dt.date
    cnt = d[d["day"] >= start].groupby("day").size()
    idx = pd.date_range(start, today, freq="D").date
    cnt = cnt.reindex(idx, fill_value=0)
    fig = px.line(
        x=list(cnt.index),
        y=cnt.values,
        markers=True,
        template=TEMPLATE,
        labels={"x": "تاریخ", "y": "تعداد اگهی"},
        color_discrete_sequence=["#FFB74D"],
    )
    fig.update_layout(title="روند اگهی‌ها در ۳۰ روز اخیر (بر اساس تاریخ انتشار)", margin=dict(l=10, r=10, t=50, b=10))
    return fig


def fig_pie_jobtype(df: pd.DataFrame):
    """نمودار ۴ — Pie: توزیع نوع همکاری."""
    df = _filled(df)
    s = df["job_type"].value_counts().head(8)
    fig = px.pie(values=s.values, names=s.index, template=TEMPLATE)
    fig.update_layout(title="توزیع نوع همکاری", margin=dict(l=10, r=10, t=50, b=10))
    fig.update_traces(textinfo="percent+label", textposition="inside")
    return fig


def fig_scatter_companies(df: pd.DataFrame):
    """نمودار ۵ — Scatter: شرکت‌ها (تعداد اگهی در برابر میانگین حقوق)؛ در نبود حقوق، رشد تجمعی."""
    df = _filled(df)
    comp = (
        df.groupby("company")
        .agg(count=("id", "count"), salary=("salary_mid", "mean"))
        .reset_index()
    )
    if comp["salary"].notna().sum() >= 3:
        d = comp[comp["salary"].notna()]
        fig = px.scatter(
            d,
            x="count",
            y="salary",
            size="count",
            hover_name="company",
            template=TEMPLATE,
            labels={"count": "تعداد اگهی", "salary": "میانگین حقوق"},
            color_discrete_sequence=["#81C784"],
        )
        fig.update_layout(title="شرکت‌ها: تعداد اگهی در برابر میانگین حقوق", margin=dict(l=10, r=10, t=50, b=10))
    else:
        d = df.dropna(subset=["first_seen_local"]).copy()
        d["day"] = d["first_seen_local"].dt.date
        cum = d.groupby("day").size().cumsum()
        fig = px.scatter(
            x=list(cum.index),
            y=cum.values,
            template=TEMPLATE,
            labels={"x": "تاریخ", "y": "تعداد تجمعی اگهی"},
            color_discrete_sequence=["#81C784"],
        )
        fig.update_traces(mode="lines+markers")
        fig.update_layout(title="رشد تجمعی اگهی‌های شناسایی‌شده", margin=dict(l=10, r=10, t=50, b=10))
    return fig


def latest_table(df: pd.DataFrame):
    df = _filled(df)
    d = df.sort_values("first_seen_local", ascending=False).head(20)
    rows = []
    for _, r in d.iterrows():
        salary = r["salary_text"] or (f"{int(r['salary_mid'])} میلیون" if pd.notna(r["salary_mid"]) else "—")
        seen = r["first_seen_local"].strftime("%Y-%m-%d %H:%M") if pd.notna(r["first_seen_local"]) else "—"
        rows.append(
            {
                "title": f"[{str(r['title'])[:80]}]({r['url']})" if r["url"] else str(r["title"])[:80],
                "company": r["company"],
                "city": r["city"],
                "job_type": r["job_type"],
                "experience": r["experience"],
                "salary": salary,
                "first_seen": seen,
            }
        )
    return dash_table.DataTable(
        data=rows,
        columns=[
            {"name": "عنوان شغلی", "id": "title", "type": "markdown", "presentation": "markdown"},
            {"name": "شرکت", "id": "company"},
            {"name": "شهر", "id": "city"},
            {"name": "نوع همکاری", "id": "job_type"},
            {"name": "سطح تجربه", "id": "experience"},
            {"name": "حقوق", "id": "salary"},
            {"name": "زمان شناسایی", "id": "first_seen"},
        ],
        style_table={"overflowX": "auto"},
        style_cell={"textAlign": "right", "fontFamily": FONT, "fontSize": 13, "padding": "6px"},
        style_header={"backgroundColor": "#303030", "fontWeight": "bold"},
        style_data={"backgroundColor": "rgba(0,0,0,0)", "color": "white"},
        markdown_options={"link_target": "_blank"},
        page_size=20,
    )


def empty_layout():
    return dbc.Container(
        [
            html.H2("هنوز داده‌ای در دیتابیس نیست", className="mt-5 text-center"),
            html.P("اولین بک‌فیل را اجرا کنید:", className="text-center text-muted"),
            html.Pre(
                "python -m scripts.scrape_once --site jobvision --backfill",
                className="bg-dark text-info p-3 rounded text-center",
            ),
            html.P("یا فقط جدیدترین‌ها:", className="text-center text-muted"),
            html.Pre(
                "python -m scripts.scrape_once --site jobvision",
                className="bg-dark text-info p-3 rounded text-center",
            ),
        ],
        style=RTL,
        fluid=True,
    )


def build(df: pd.DataFrame, run):
    now = datetime.now()
    today = now.date()
    week_ago = pd.Timestamp(today) - timedelta(days=7)

    new_today = int((df["first_seen_local"].dt.date == today).sum())
    new_week = int((df["first_seen_local"] >= week_ago).sum())
    filled_count = int((~df["is_skeleton"]).sum()) if "is_skeleton" in df.columns else len(df)

    if run is not None:
        stamp = run.finished_at or run.started_at
        stamp_str = stamp.strftime("%Y-%m-%d %H:%M")
        run_info = f"آخرین بررسی اسکرپر: {stamp_str} | وضعیت: {run.status} | اگهی جدید همان اجرا: {run.new_count}"
        badge_color = "success" if run.status == "success" else ("danger" if run.status == "error" else "secondary")
        run_badge = dbc.Badge(f"{run.site} — {run.status}", color=badge_color, className="ms-2")
    else:
        run_info = "هنوز اسکرپری اجرا نشده است."
        run_badge = dbc.Badge("بدون اجرا", color="secondary", className="ms-2")

    return dbc.Container(
        [
            html.H1(
                [
                    "ایران جاب مانیتور ",
                    html.Small("داشبورد لحظه‌ای آگهی‌های شغلی", className="text-muted h4"),
                    run_badge,
                ],
                className="mt-4 mb-1",
            ),
            html.P(run_info, className="text-muted"),
            dbc.Row(
                [
                    kpi_card(len(df), "کل اگهی‌های ذخیره‌شده"),
                    kpi_card(filled_count, "اگهی با جزئیات کامل"),
                    kpi_card(new_today, "اگهی جدید امروز"),
                    kpi_card(new_week, "اگهی ۷ روز اخیر"),
                    kpi_card(df["company"].nunique(), "شرکت‌های فعال"),
                    kpi_card(df["site"].nunique(), "سایت‌های پایش‌شده"),
                ],
                className="g-2 mb-4",
            ),
            dbc.Row(
                [
                    dbc.Col(dcc.Graph(figure=fig_bar_cities(df)), md=7),
                    dbc.Col(dcc.Graph(figure=fig_donut_experience(df)), md=5),
                ],
                className="g-3 mb-2",
            ),
            dbc.Row([dbc.Col(dcc.Graph(figure=fig_line_trend(df)))], className="g-3 mb-2"),
            dbc.Row(
                [
                    dbc.Col(dcc.Graph(figure=fig_pie_jobtype(df)), md=6),
                    dbc.Col(dcc.Graph(figure=fig_scatter_companies(df)), md=6),
                ],
                className="g-3 mb-2",
            ),
            html.H4("آخرین اگهی‌های شناسایی‌شده", className="mt-3"),
            latest_table(df),
            html.Footer(
                f"آخرین به‌روزرسانی داشبورد: {now:%Y-%m-%d %H:%M:%S} — رفرش خودکار هر {DASH_REFRESH_SECONDS} ثانیه",
                className="text-muted small mt-4 mb-4",
            ),
        ],
        style=RTL,
        fluid=True,
    )


@app.callback(Output("main", "children"), Input("interval", "n_intervals"))
def refresh(_n):
    df, run = load_data()
    if df.empty:
        return empty_layout()
    return build(df, run)


if __name__ == "__main__":
    log.info("داشبورد روی http://%s:%s اجرا می‌شود", DASH_HOST, DASH_PORT)
    app.run(host=DASH_HOST, port=DASH_PORT, debug=False)
