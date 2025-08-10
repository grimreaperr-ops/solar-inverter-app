import streamlit as st
import plotly.graph_objects as go
import plotly.express as px

def create_gauge(value, title, min_val, max_val, color_ranges):
    """Create a gauge chart"""
    fig = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = value,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': title, 'font': {'size': 16}},
        delta = {'reference': (max_val + min_val) / 2},
        gauge = {
            'axis': {'range': [min_val, max_val], 'tickwidth': 1, 'tickcolor': "darkblue"},
            'bar': {'color': "darkblue"},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [color_range[0], color_range[1]], 'color': color_range[2]}
                for color_range in color_ranges
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': max_val * 0.9
            }
        }
    ))
    
    fig.update_layout(
        height=300,
        margin=dict(l=20, r=20, t=40, b=20),
        font={'color': "darkblue", 'family': "Arial"}
    )
    
    return fig

def create_status_card(title, value, icon, educational_mode=False, explanation=""):
    """Create a status card with metric"""
    col1, col2 = st.columns([1, 4])
    
    with col1:
        st.markdown(f"<div style='font-size: 2em; text-align: center;'>{icon}</div>", 
                   unsafe_allow_html=True)
    
    with col2:
        st.metric(title, value)
        if educational_mode and explanation:
            with st.expander("ℹ️ Learn more"):
                st.write(explanation)

def create_alert_card(alert_type, message):
    """Create an alert card"""
    if alert_type == 'error':
        st.error(f"🚨 {message}")
    elif alert_type == 'warning':
        st.warning(f"⚠️ {message}")
    else:
        st.info(f"ℹ️ {message}")

def create_power_flow_diagram(solar_power, load_power, battery_power, grid_power):
    """Create a power flow diagram"""
    # Create a simple flow diagram using Plotly
    fig = go.Figure()
    
    # Add nodes (rectangles)
    nodes = [
        {'name': 'Solar\nPanels', 'x': 0, 'y': 2, 'power': solar_power},
        {'name': 'Inverter', 'x': 2, 'y': 2, 'power': 0},
        {'name': 'Battery', 'x': 1, 'y': 0, 'power': battery_power},
        {'name': 'Load', 'x': 4, 'y': 2, 'power': load_power},
        {'name': 'Grid', 'x': 4, 'y': 0, 'power': grid_power}
    ]
    
    # Add rectangles for nodes
    for node in nodes:
        fig.add_shape(
            type="rect",
            x0=node['x']-0.3, y0=node['y']-0.3,
            x1=node['x']+0.3, y1=node['y']+0.3,
            line=dict(color="black", width=2),
            fillcolor="lightblue"
        )
        
        fig.add_annotation(
            x=node['x'], y=node['y'],
            text=f"{node['name']}<br>{node['power']:.2f} kW",
            showarrow=False,
            font=dict(size=10)
        )
    
    # Add arrows for power flow
    arrows = [
        {'from': (0, 2), 'to': (2, 2), 'power': solar_power},  # Solar to Inverter
        {'from': (2, 2), 'to': (4, 2), 'power': load_power},  # Inverter to Load
    ]
    
    if battery_power > 0:  # Charging
        arrows.append({'from': (2, 2), 'to': (1, 0), 'power': battery_power})
    elif battery_power < 0:  # Discharging
        arrows.append({'from': (1, 0), 'to': (2, 2), 'power': abs(battery_power)})
    
    for arrow in arrows:
        fig.add_annotation(
            x=arrow['to'][0], y=arrow['to'][1],
            ax=arrow['from'][0], ay=arrow['from'][1],
            xref="x", yref="y",
            axref="x", ayref="y",
            arrowhead=2,
            arrowsize=1,
            arrowwidth=max(1, arrow['power']),
            arrowcolor="red" if arrow['power'] < 0 else "green"
        )
    
    fig.update_layout(
        title="Power Flow Diagram",
        xaxis=dict(range=[-1, 5], showgrid=False, showticklabels=False),
        yaxis=dict(range=[-1, 3], showgrid=False, showticklabels=False),
        height=400,
        showlegend=False
    )
    
    return fig

def create_time_series_chart(df, y_columns, title, y_label):
    """Create a time series chart"""
    fig = px.line(df, x='timestamp', y=y_columns, title=title)
    fig.update_layout(
        yaxis_title=y_label,
        xaxis_title="Time",
        hovermode='x unified'
    )
    return fig

def create_efficiency_chart(df):
    """Create an efficiency trend chart"""
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df['timestamp'],
        y=df['efficiency'],
        mode='lines',
        name='Efficiency',
        line=dict(color='blue', width=2)
    ))
    
    # Add efficiency target line
    fig.add_hline(y=90, line_dash="dash", line_color="green", 
                  annotation_text="Target Efficiency (90%)")
    
    fig.update_layout(
        title="System Efficiency Over Time",
        yaxis_title="Efficiency (%)",
        xaxis_title="Time",
        yaxis=dict(range=[70, 100])
    )
    
    return fig

def create_battery_status_chart(df):
    """Create battery status visualization"""
    fig = go.Figure()
    
    # Battery level
    fig.add_trace(go.Scatter(
        x=df['timestamp'],
        y=df['battery_level'],
        mode='lines',
        name='Battery Level (%)',
        yaxis='y',
        line=dict(color='green', width=2)
    ))
    
    # Battery voltage
    fig.add_trace(go.Scatter(
        x=df['timestamp'],
        y=df['battery_voltage'],
        mode='lines',
        name='Battery Voltage (V)',
        yaxis='y2',
        line=dict(color='orange', width=2)
    ))
    
    fig.update_layout(
        title="Battery Status Over Time",
        xaxis_title="Time",
        yaxis=dict(
            title="Battery Level (%)",
            side="left",
            range=[0, 100]
        ),
        yaxis2=dict(
            title="Battery Voltage (V)",
            side="right",
            overlaying="y",
            range=[40, 60]
        ),
        hovermode='x unified'
    )
    
    return fig
