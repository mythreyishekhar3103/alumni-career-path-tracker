
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from textwrap import shorten

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Career Flow",
    page_icon="🔄",
    layout="wide"
)

# --------------------------------------------------
# TITLE
# --------------------------------------------------

st.title("🔄 Career Flow Analysis")

st.markdown(
    """
    Explore career transitions, job categories and
    industry relationships using interactive Sankey diagrams.
    """
)

# --------------------------------------------------
# LOAD DATASET
# --------------------------------------------------

try:
    jobs_df = pd.read_csv("data/jobss.csv")

    jobs_df.columns = jobs_df.columns.str.strip()

except Exception as e:
    st.error(f"Error Loading Dataset: {e}")
    st.stop()

if jobs_df.empty:
    st.warning("The dataset is empty.")
    st.stop()

# --------------------------------------------------
# DATASET PREVIEW
# --------------------------------------------------

with st.expander("📄 View Dataset Preview"):

    st.dataframe(
        jobs_df.head(10),
        use_container_width=True
    )

# --------------------------------------------------
# SANKEY DIAGRAM FUNCTION
# --------------------------------------------------

def create_sankey(
    df,
    source_column,
    target_column,
    top_n=10
):

    # Select required columns
    temp_df = df[
        [source_column, target_column]
    ].copy()

    # Clean data
    temp_df[source_column] = (
        temp_df[source_column]
        .astype("string")
        .str.strip()
    )

    temp_df[target_column] = (
        temp_df[target_column]
        .astype("string")
        .str.strip()
    )

    temp_df = temp_df.dropna()

    temp_df = temp_df[
        (temp_df[source_column] != "") &
        (temp_df[target_column] != "")
    ]

    if temp_df.empty:
        raise ValueError("No valid data available.")

    # Find top categories
    top_sources = (
        temp_df[source_column]
        .value_counts()
        .head(top_n)
        .index
    )

    top_targets = (
        temp_df[target_column]
        .value_counts()
        .head(top_n)
        .index
    )

    # Group less frequent categories
    temp_df[source_column] = temp_df[
        source_column
    ].apply(
        lambda x: x if x in top_sources else "Other Sources"
    )

    temp_df[target_column] = temp_df[
        target_column
    ].apply(
        lambda x: x if x in top_targets else "Other Targets"
    )

    # Count connections
    flow_df = (
        temp_df.groupby(
            [source_column, target_column]
        )
        .size()
        .reset_index(name="Count")
    )

    # Create source and target labels
    source_labels = (
        flow_df[source_column]
        .unique()
        .tolist()
    )

    target_labels = (
        flow_df[target_column]
        .unique()
        .tolist()
    )

    # Keep source and target nodes separate
    labels = source_labels + target_labels

    source_map = {
        value: index
        for index, value in enumerate(source_labels)
    }

    target_map = {
        value: index + len(source_labels)
        for index, value in enumerate(target_labels)
    }

    # Generate Sankey connections
    source = [
        source_map[value]
        for value in flow_df[source_column]
    ]

    target = [
        target_map[value]
        for value in flow_df[target_column]
    ]

    values = flow_df["Count"].tolist()

    # Shorten labels for readability
    display_labels = [
        shorten(
            str(label),
            width=30,
            placeholder="..."
        )
        for label in labels
    ]

    # Position source nodes
    source_y = [
        (i + 0.5) / len(source_labels)
        for i in range(len(source_labels))
    ]

    # Position target nodes
    target_y = [
        (i + 0.5) / len(target_labels)
        for i in range(len(target_labels))
    ]

    node_x = (
        [0.02] * len(source_labels) +
        [0.98] * len(target_labels)
    )

    node_y = source_y + target_y

    # Create Sankey chart
    fig = go.Figure(
        data=[
            go.Sankey(

                arrangement="fixed",

                node=dict(

                    pad=25,

                    thickness=20,

                    label=display_labels,

                    customdata=labels,

                    x=node_x,

                    y=node_y,

                    line=dict(
                        color="gray",
                        width=0.5
                    ),

                    hovertemplate=(
                        "%{customdata}"
                        "<extra></extra>"
                    )
                ),

                link=dict(

                    source=source,

                    target=target,

                    value=values,

                    hovertemplate=(
                        "Connections: %{value}"
                        "<extra></extra>"
                    )
                )
            )
        ]
    )

    fig.update_layout(

        title=dict(
            text=f"{source_column} → {target_column}",
            x=0.02
        ),

        font=dict(
            size=12
        ),

        height=700,

        margin=dict(
            l=30,
            r=30,
            t=80,
            b=40
        ),

        autosize=True
    )

    return fig


# --------------------------------------------------
# CAREER FLOW SELECTION
# --------------------------------------------------

st.markdown("---")

st.subheader("⚙️ Select Career Flow")

available_columns = jobs_df.columns.tolist()

if len(available_columns) < 2:
    st.error("At least two dataset columns are required.")
    st.stop()

# Default columns
default_source = (
    "Job Title"
    if "Job Title" in available_columns
    else available_columns[0]
)

default_target = (
    "Role Category"
    if "Role Category" in available_columns
    else available_columns[1]
)

col1, col2 = st.columns(2)

with col1:

    source_column = st.selectbox(
        "Source Column",
        available_columns,
        index=available_columns.index(default_source)
    )

with col2:

    target_column = st.selectbox(
        "Target Column",
        available_columns,
        index=available_columns.index(default_target)
    )

# Number of categories
top_n = st.slider(
    "Number of categories to display",
    min_value=5,
    max_value=15,
    value=10
)

st.caption(
    "Less frequent categories are grouped into Other "
    "to improve chart readability."
)

# --------------------------------------------------
# GENERATE CAREER FLOW
# --------------------------------------------------

if st.button(
    "Generate Career Flow",
    use_container_width=True
):

    if source_column == target_column:

        st.warning(
            "Please select two different columns."
        )

    else:

        try:

            fig = create_sankey(
                jobs_df,
                source_column,
                target_column,
                top_n
            )

            st.markdown("---")

            st.subheader("📊 Career Flow Visualization")

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={
                    "displayModeBar": True,
                    "scrollZoom": True,
                    "displaylogo": False
                }
            )

        except Exception as e:

            st.error(
                f"Unable to generate Career Flow: {e}"
            )

# --------------------------------------------------
# QUICK CAREER FLOWS
# --------------------------------------------------

st.markdown("---")

st.subheader("🚀 Explore Popular Career Flows")

quick_flows = []

if (
    "Job Title" in available_columns and
    "Role Category" in available_columns
):
    quick_flows.append(
        ("Job Title → Role Category",
         "Job Title",
         "Role Category")
    )

if (
    "Role Category" in available_columns and
    "Industry" in available_columns
):
    quick_flows.append(
        ("Role Category → Industry",
         "Role Category",
         "Industry")
    )

if (
    "Functional Area" in available_columns and
    "Role Category" in available_columns
):
    quick_flows.append(
        ("Functional Area → Role Category",
         "Functional Area",
         "Role Category")
    )

if quick_flows:

    selected_flow = st.selectbox(
        "Choose a predefined career flow",
        [flow[0] for flow in quick_flows]
    )

    if st.button(
        "Explore Selected Flow",
        use_container_width=True
    ):

        selected = next(
            flow for flow in quick_flows
            if flow[0] == selected_flow
        )

        try:

            fig = create_sankey(
                jobs_df,
                selected[1],
                selected[2],
                top_n=10
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={
                    "displayModeBar": True,
                    "displaylogo": False
                }
            )

        except Exception as e:

            st.error(
                f"Unable to generate flow: {e}"
            )

else:

    st.info(
        "No predefined career flows are available "
        "for the current dataset columns."
    )

# --------------------------------------------------
# CAREER FLOW INSIGHTS
# --------------------------------------------------

st.markdown("---")

st.subheader("📌 Career Flow Insights")

col1, col2, col3 = st.columns(3)

with col1:

    st.metric(
        "Total Job Records",
        len(jobs_df)
    )

with col2:

    if "Role Category" in jobs_df.columns:

        st.metric(
            "Role Categories",
            jobs_df["Role Category"].nunique()
        )

with col3:

    if "Industry" in jobs_df.columns:

        st.metric(
            "Industries",
            jobs_df["Industry"].nunique()
        )

st.info(
    """
    **What can you understand from Career Flow?**

    - Popular job categories
    - Industry-wise role distribution
    - Relationships between job titles and roles
    - Frequently occurring career pathways
    - Connections between different career areas
    """
)

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("---")

st.caption(
    "Alumni Career Path Tracker | Career Flow Analytics"
)
