import plotly.graph_objects as go
from datetime import datetime, timedelta

# Referencny den, od ktoreho sa pocitaju intervaly providerov.
today = datetime(2026, 4, 21)

# Provider data: (name, start_date, end_date, color)
providers = [
    ("MET", today, today + timedelta(days=10), "#FF6B6B"),
    ("Visual Crossing", today - timedelta(days=365), today + timedelta(days=14), "#4ECDC4"),
    ("Open-Meteo", today - timedelta(days=365), today + timedelta(days=14), "#45B7D1"),
    ("Solcast", today - timedelta(days=365), today - timedelta(days=7), "#FFA07A"),
    ("MeteoSource", today, today + timedelta(days=1), "#6C5CE7"),
    ("SHMU", today - timedelta(days=33), today, "#F7DC6F"),
]

fig = go.Figure()
row_step = 0.58


def add_label(x, y, text, color, size=10):
    """Prida textove oznacenie nad danym riadkom."""
    fig.add_annotation(
        x=x,
        y=y,
        text=text,
        showarrow=False,
        yshift=11,
        font=dict(size=size, color=color),
        bgcolor="rgba(255,255,255,0.7)",
        borderpad=2,
    )

# Vykresli casove useky pre jednotlivych providerov.
for idx, (name, start_date, end_date, color) in enumerate(providers):
    y = idx * row_step
    fig.add_trace(go.Scatter(
        x=[start_date, end_date],
        y=[y, y],
        mode='lines+markers',
        name=name,
        line=dict(color=color, width=11),
        marker=dict(size=8, color=color, symbol='circle'),
        hovertemplate=f"<b>{name}</b><br>From: %{{x|%d.%m.%Y}}<br>To: %{{x|%d.%m.%Y}}<extra></extra>",
        showlegend=False,
    ))

    # Specialne popisy pre providerov s fixnym intervalom.
    if name in {"Visual Crossing", "Open-Meteo"}:
        add_label(today - timedelta(days=42), y, "365+ days", color)
        add_label(today + timedelta(days=7), y, "~14 days", color)
    elif name == "Solcast":
        add_label(today - timedelta(days=42), y, "365+ days", color)
    elif name == "SHMU":
        add_label(today - timedelta(days=16), y, "~33 days", color)
    else:
        days_range = (end_date - start_date).days
        mid_date = start_date + (end_date - start_date) / 2
        label = f"{days_range} day" if days_range == 1 else f"{days_range} days"
        add_label(mid_date, y, label, color)

# Zvysrazni aktualny den vertikalnou ciarou.
fig.add_shape(
    type="line",
    x0=today,
    x1=today,
    y0=-0.20,
    y1=(len(providers) - 1) * row_step + 0.20,
    line=dict(color="darkred", width=3),
)

fig.add_annotation(
    x=today,
    y=-0.35,
    text="<b>TODAY</b>",
    showarrow=False,
    font=dict(size=12, color="darkred"),
    bgcolor="rgba(255,200,200,0.8)",
    bordercolor="darkred",
    borderwidth=2,
    borderpad=5,
)

fig.add_shape(
    type="rect",
    x0=today - timedelta(days=7),
    x1=today,
    y0=3 * row_step - 0.16,
    y1=3 * row_step + 0.16,
    line=dict(color="#C45A30", width=1, dash="dot"),
    fillcolor="rgba(255,160,122,0.18)",
)
fig.add_annotation(
    x=today - timedelta(days=3.5),
    y=3 * row_step + 0.22,
    text="7-day gap",
    showarrow=False,
    font=dict(size=9, color="#C45A30"),
    bgcolor="rgba(255,255,255,0.75)",
    borderpad=2,
)

fig.update_layout(
    title="Data Availability by Provider",
    xaxis_title="",
    yaxis_title="",
    hovermode='closest',
    height=430,
    width=980,
    yaxis=dict(
        ticktext=[name for name, _, _, _ in providers],
        tickvals=[i * row_step for i in range(len(providers))],
        autorange="reversed",
        ticklabelposition="outside",
        ticklabelstandoff=10,
    ),
    xaxis=dict(
        type="date",
        showgrid=True,
        gridcolor="lightgray",
        range=[today - timedelta(days=60), today + timedelta(days=14)],
        showticklabels=False,
    ),
    plot_bgcolor="rgba(250,250,250,0.8)",
    font=dict(size=11),
    margin=dict(l=170, r=40, t=70, b=40),
)

fig.show()
