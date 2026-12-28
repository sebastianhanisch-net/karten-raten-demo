"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben."""

import plotly.graph_objects as go

import krt_constants as C
from krt_evaluation import de


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=40, b=10), legend=dict(orientation="h", y=1.02, x=0, yanchor="bottom"), plot_bgcolor="rgba(0,0,0,0)", barmode="group",
                      bargap=0.25, bargroupgap=0.08, separators=",.")
    return lock_axes(fig)


def situation_label(row) -> str:
    """Kurze Beschriftung einer Lage: Sitz 1 = Sie beginnen, Sitz 2 = der andere beginnt."""
    where = {"": "erster Zug", "pb": "gegen Einsatz", "p": "nach Passen", "b": "gegen Einsatz"}[row["hist"]]
    text = f"Sitz {row['seat'] + 1} · {C.CARD_NAMES[row['card']]}, {where}"
    return f"<b>{text}</b>" if row["highlight"] else text


def build_strategy(rows):
    """Je Lage der Anteil „setzen“ bzw. „mitgehen“: Raten neben Gleichgewicht; die hervorgehobenen Lagen (Dame gegen Einsatz, Bube am Setzen) liegen auf einem grauen Band."""
    labels = [situation_label(r) for r in rows]
    fig = go.Figure()
    for name, key, color in (("Raten", "raten", C.COLOR_GUESS), ("Gleichgewicht (α = 1/6)", "gg", C.COLOR_EQUILIBRIUM)):
        values = [float(r[key]) * 100 for r in rows]
        fig.add_trace(go.Bar(y=labels, x=values, orientation="h", name=name, marker_color=color,
                             customdata=[[r["action"]] for r in rows], hovertemplate="%{y}<br>%{customdata[0]}: %{x:.0f} %<extra>" + name + "</extra>"))
    for i, r in enumerate(rows):
        if r["highlight"]:
            fig.add_shape(type="rect", xref="paper", x0=0, x1=1, yref="y", y0=i - 0.5, y1=i + 0.5, fillcolor=C.HIGHLIGHT_BAND, line_width=0, layer="below")
    fig.update_xaxes(title_text="Anteil „setzen“ bzw. „mitgehen“ (%)", range=[0, 104], tickvals=[0, 25, 50, 75, 100])
    fig.update_yaxes(autorange="reversed", categoryorder="array", categoryarray=labels)
    return _base(fig, 560)


def build_gain(values: dict):
    """Gewinn je Hand gegen den gewählten Gegner: je Spiel Raten neben Gleichgewicht, mit Zahlen an den Balken. `values[Spiel] = (Raten, Gleichgewicht)`."""
    games = [g for g in C.GAMES if g in values]
    fig = go.Figure()
    for idx, (name, color) in enumerate((("Raten", C.COLOR_GUESS), ("Gleichgewicht", C.COLOR_EQUILIBRIUM))):
        ys = [float(values[g][idx]) for g in games]
        fig.add_trace(go.Bar(x=[C.GAME_NAMES[g] for g in games], y=ys, name=name, marker_color=color, text=[de(y, sign=True) for y in ys], textposition="outside",
                             cliponaxis=False, hovertemplate="%{x}: %{text} Chips je Hand<extra>" + name + "</extra>"))
    fig.update_yaxes(title_text="Gewinn (Chips je Hand, Mittel beider Sitze)", range=list(C.GAIN_RANGE), zeroline=True, zerolinewidth=1, zerolinecolor="rgba(128,128,128,0.8)")
    return _base(fig, 380)
