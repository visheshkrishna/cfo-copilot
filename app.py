import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from agent.planner import process_query

# Add caching for better performance
@st.cache_data(ttl=300)  # Cache for 5 minutes
def get_cached_process_query(prompt):
    """Cache results for identical queries to avoid reprocessing"""
    return process_query(prompt)

# Page config
st.set_page_config(
    page_title="CFO Copilot",
    page_icon="💼",
    layout="wide"
)

# Define create_chart function FIRST (before it's used)
def create_chart(data, chart_type):
    """Create appropriate chart based on data and chart_type"""
    
    if chart_type == "bar":
        # Revenue vs Budget bar chart
        fig = go.Figure(data=[
            go.Bar(name='Actual', x=['Revenue'], y=[data['actual']], marker_color='#2E86AB'),
            go.Bar(name='Budget', x=['Revenue'], y=[data['budget']], marker_color='#A23B72')
        ])
        fig.update_layout(
            title=f"Revenue: Actual vs Budget ({data['month']})",
            yaxis_title="Amount (USD)",
            barmode='group',
            height=400
        )
        return fig
    
    elif chart_type == "line":
        # Gross Margin trend line chart
        months = [d['month'] for d in data]
        margins = [d['gross_margin_pct'] for d in data]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=months, 
            y=margins,
            mode='lines+markers',
            name='Gross Margin %',
            line=dict(color='#2E86AB', width=3),
            marker=dict(size=8)
        ))
        fig.update_layout(
            title="Gross Margin % Trend",
            xaxis_title="Month",
            yaxis_title="Gross Margin %",
            height=400,
            hovermode='x unified'
        )
        return fig
    
    elif chart_type == "pie":
        # Opex breakdown pie chart
        categories = [d['category'] for d in data]
        amounts = [d['amount'] for d in data]
        
        fig = go.Figure(data=[go.Pie(
            labels=categories,
            values=amounts,
            hole=0.3,
            marker=dict(colors=['#2E86AB', '#A23B72', '#F18F01', '#C73E1D'])
        )])
        fig.update_layout(
            title="Operating Expenses Breakdown",
            height=400
        )
        return fig
    
    elif chart_type == "metric":
        # Metric display (for EBITDA or Cash Runway)
        if 'ebitda' in data:
            # EBITDA metric
            fig = go.Figure()
            fig.add_trace(go.Indicator(
                mode="number+delta",
                value=data['ebitda'],
                title={"text": f"EBITDA ({data['month']})"},
                number={'prefix': "$", 'valueformat': ",.0f"},
                delta={'reference': 0},
                domain={'x': [0, 1], 'y': [0, 1]}
            ))
            fig.update_layout(height=300)
            return fig
            
        elif 'runway_months' in data:
            # Cash runway metric
            fig = go.Figure()
            fig.add_trace(go.Indicator(
                mode="number",
                value=data['runway_months'],
                title={"text": "Cash Runway"},
                number={'suffix': " months", 'valueformat': ".1f"},
                domain={'x': [0, 1], 'y': [0, 1]}
            ))
            fig.update_layout(height=300)
            return fig
    
    return None

# Title
st.title("💼 CFO Copilot")
st.markdown("Ask questions about your financial data and get instant answers with charts.")

# Sidebar with example questions
with st.sidebar:
    st.header("📊 Example Questions")
    st.markdown("""
    Try asking:
    - What was June 2025 revenue vs budget?
    - Show me gross margin trend for last 3 months
    - Break down Opex by category for June 2025
    - What is our EBITDA for June 2025?
    - What is our cash runway right now?
    """)
    
    st.markdown("---")
    st.markdown("**Data Range:** Jan 2023 - Dec 2025")
    st.markdown("**Entities:** ParentCo, EMEA")
    st.markdown("**Currencies:** USD, EUR (auto-converted)")

# Initialize session state for chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        
        # Display chart if available
        if "chart" in message and message["chart"] is not None:
            st.plotly_chart(message["chart"], use_container_width=True)

# Chat input
if prompt := st.chat_input("Ask a financial question..."):
    # Add user message to chat
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Get response from agent (using cached version)
    with st.chat_message("assistant"):
        with st.spinner("Analyzing..."):
            try:
                text_response, data, chart_type = get_cached_process_query(prompt)
                
                # Display text response
                st.markdown(text_response)
                
                # Generate and display chart
                chart = None
                if data and chart_type:
                    chart = create_chart(data, chart_type)
                    if chart:
                        st.plotly_chart(chart, use_container_width=True)
                
                # Save assistant response to chat history
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": text_response,
                    "chart": chart
                })
                
            except Exception as e:
                error_msg = f"Sorry, I encountered an error: {str(e)}"
                st.error(error_msg)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_msg,
                    "chart": None
                })

