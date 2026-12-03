from datetime import datetime        
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from model_loader import model, model_information
from fuzzy_engine import calculate_maintenance_priority
# Configuration de la page

st.set_page_config(
    page_title="Predictive Maintenance System",
    page_icon="⚙️",
    
    layout="wide"
)
# Initialize diagnostic history
if "diagnostic_history" not in st.session_state:
    st.session_state.diagnostic_history = []

# Titre principal

st.title("⚙️ Predictive Maintenance System")
st.subheader("System Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total Diagnostics",
        len(st.session_state.diagnostic_history)
    )

with col2:
    urgent_count = sum(
        item["Maintenance Level"] == "URGENT"
        for item in st.session_state.diagnostic_history
    )

    st.metric("Urgent Alerts", urgent_count)

with col3:
    medium_count = sum(
        item["Maintenance Level"] == "MEDIUM"
        for item in st.session_state.diagnostic_history
    )

    st.metric("Medium Alerts", medium_count)

st.markdown(
    """
    ### Intelligent Machine Monitoring and Diagnosis

    This application combines Machine Learning
    and Fuzzy Logic to predict machine failures
    and evaluate maintenance priorities.
    """
)

st.divider()
st.sidebar.header("Machine Parameters")

machine_type = st.sidebar.selectbox(
    "Machine Type",
    ["L", "M", "H"]
)

air_temperature = st.sidebar.number_input(
    "Air Temperature [K]",
    min_value=295.0,
    max_value=305.0,
    value=300.0,
    step=0.5
)

process_temperature = st.sidebar.number_input(
    "Process Temperature [K]",
    min_value=305.0,
    max_value=315.0,
    value=310.0,
    step=0.5
)

rotational_speed = st.sidebar.number_input(
    "Rotational Speed [rpm]",
    min_value=1000,
    max_value=3000,
    value=1500
)

torque = st.sidebar.number_input(
    "Torque [Nm]",
    min_value=3.0,
    max_value=80.0,
    value=40.0,
    step=1.0
)

tool_wear = st.sidebar.number_input(
    "Tool Wear [min]",
    min_value=0,
    max_value=253,
    value=100
)

st.sidebar.divider()

analyze_button = st.sidebar.button(
    "Run Intelligent Diagnosis",
    type="primary",
    use_container_width=True
)
machine_data = {
    "Type": machine_type,
    "Air temperature [K]": air_temperature,
    "Process temperature [K]": process_temperature,
    "Rotational speed [rpm]": rotational_speed,
    "Torque [Nm]": torque,
    "Tool wear [min]": tool_wear
}

input_data = pd.DataFrame([machine_data])
if "diagnostic_history" not in st.session_state:

    st.session_state.diagnostic_history = []

if analyze_button:
       

    # 1. Prédiction Machine Learning

    failure_probability = model.predict_proba(
        input_data
    )[0, 1]

    # 2. Calcul de l'échauffement

    overheating = (
        process_temperature - air_temperature
    )

    # 3. Calcul de la priorité floue

    priority_score = calculate_maintenance_priority(
        failure_probability,
        tool_wear,
        overheating
    )

    # 4. Détermination du niveau de maintenance

    if priority_score < 40:
        maintenance_level = "LOW"
        status_color = "success"

    elif priority_score < 70:
        maintenance_level = "MEDIUM"
        status_color = "warning"

    else:
        maintenance_level = "URGENT"
        status_color = "error"
        # Enregistrement du diagnostic

    history_entry = {
        "Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Machine Type": machine_type,
        "Failure Probability": failure_probability,
        "Priority Score": priority_score,
        "Maintenance Level": maintenance_level
    }

    st.session_state.diagnostic_history.append(
        history_entry
    )

    # 5. Affichage du résultat

    st.divider()

    st.header("Intelligent Diagnosis Results")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Failure Probability",
            f"{failure_probability:.2%}"
        )

    with col2:
        st.metric(
            "Maintenance Priority",
            f"{priority_score:.2f}/100"
        )

    with col3:
        st.metric(
            "Overheating",
            f"{overheating:.2f} K"
        )

    # 6. Niveau de maintenance

    st.subheader("Maintenance Recommendation")

    if maintenance_level == "LOW":
        st.success(
            "LOW PRIORITY: Normal monitoring recommended."
        )

    elif maintenance_level == "MEDIUM":
        st.warning(
            "MEDIUM PRIORITY: Schedule maintenance inspection."
        )

    else:
        st.error(
            "URGENT PRIORITY: Immediate maintenance inspection recommended."
        )
            # Gauge Chart

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=priority_score,

            title={
                "text": "Maintenance Priority Score"
            },

            gauge={
                "axis": {
                    "range": [0, 100]
                },

                "bar": {
                    "color": "darkblue"
                },

                "steps": [
                    {
                        "range": [0, 40],
                        "color": "lightgreen"
                    },

                    {
                        "range": [40, 70],
                        "color": "khaki"
                    },

                    {
                        "range": [70, 100],
                        "color": "lightcoral"
                    }
                ]
            }
        )
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )
    st.divider()

    st.subheader("Machine Information")

    machine_summary = pd.DataFrame(
        {
            "Parameter": [
                "Machine Type",
                "Air Temperature",
                "Process Temperature",
                "Rotational Speed",
                "Torque",
                "Tool Wear",
                "Overheating"
            ],

            "Value": [
                machine_type,
                f"{air_temperature} K",
                f"{process_temperature} K",
                f"{rotational_speed} rpm",
                f"{torque} Nm",
                f"{tool_wear} min",
                f"{overheating:.2f} K"
            ]
        }
    )

    st.dataframe(
        machine_summary,
        use_container_width=True,
        hide_index=True
    )
    st.divider()

    st.subheader("Machine Failure Prediction")

    ml_threshold = model_information["threshold"]

    if failure_probability >= ml_threshold:

        st.error(
            "The Machine Learning model predicts a potential failure."
        )

    else:

        st.success(
            "The Machine Learning model predicts normal operation."
        )

    st.caption(
        f"Decision threshold: {ml_threshold:.3f}"
    )
    st.divider()

    st.subheader("Machine Operating Parameters")

    parameter_names = [
        "Air Temperature",
        "Process Temperature",
        "Rotational Speed",
        "Torque",
        "Tool Wear"
    ]

    parameter_values = [
        air_temperature,
        process_temperature,
        rotational_speed,
        torque,
        tool_wear
    ]

    fig_parameters = go.Figure(
        data=[
            go.Bar(
                x=parameter_names,
                y=parameter_values
            )
        ]
    )

    fig_parameters.update_layout(
        title="Machine Parameters",
        xaxis_title="Parameters",
        yaxis_title="Values"
    )

    st.plotly_chart(
        fig_parameters,
        use_container_width=True
    )
st.divider()

st.header("Diagnostic History")

if st.session_state.diagnostic_history:

    history_df = pd.DataFrame(
        st.session_state.diagnostic_history
    )

    st.dataframe(
        history_df,
        use_container_width=True,
        hide_index=True
    )

    if st.button("Export Diagnostic History"):

        csv_data = history_df.to_csv(index=False)

        st.download_button(
            label="Download CSV",
            data=csv_data,
            file_name="diagnostic_history.csv",
            mime="text/csv"
        )

else:

    st.info("No diagnostic available yet.")        
    
    
    
    
    
    
    import plotly.graph_objects as go

fig_temp = go.Figure()

fig_temp.add_trace(go.Bar(
    x=["Air Temperature", "Process Temperature"],
    y=[air_temperature, process_temperature],
    text=[air_temperature, process_temperature],
    textposition="auto"
))

fig_temp.update_layout(
    title="Temperature Analysis",
    yaxis_title="Temperature (K)"
)

st.plotly_chart(fig_temp, use_container_width=True)

fig_mech = go.Figure()

fig_mech.add_trace(go.Bar(
    x=["Rotational Speed", "Torque", "Tool Wear"],
    y=[rotational_speed, torque, tool_wear],
    text=[rotational_speed, torque, tool_wear],
    textposition="auto"
))

fig_mech.update_layout(
    title="Mechanical Parameters",
    yaxis_title="Value"
)

st.plotly_chart(fig_mech, use_container_width=True)