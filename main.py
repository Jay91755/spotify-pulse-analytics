import streamlit as st
import pandas as pd
from streamlit_option_menu import option_menu
import plotly.express as px
import plotly.graph_objects as go

#Set page config

st.set_page_config(page_title="Spotify",page_icon="🔊🎶", layout="wide")

#load dataset
df = pd.read_csv("spotify.csv")

with st.sidebar:
    selected =option_menu("Main Menu", ["Dataset","Overview","Advanced Analysis","Dashboard","Data Assistant"],
        icons=["table","bar-chart","diagram-3","speedometer2","robot"],
                          menu_icon="music-note",default_index=0)

if selected == "Dataset":
    st.title("🎵Spotify Dataset Explorer")
    st.divider()

    #kpi section
    rows,col,missing = st.columns(3)
    rows.metric("Total Rows",df.shape[0])
    col.metric("Total Columns",df.shape[1])
    missing.metric("Missing Values",df.isna().sum().sum())
    st.divider()

    with st.expander("🔍 Filter Section",expanded=True):
        #col section
        st.subheader("select Columns")
        col_select = st.multiselect("Select Columns", df.columns.unique(), default=df.columns.unique())
        filter_df = df[col_select]

        #Search dataset
        st.subheader("Searching in dataset")
        search_value = st.text_input("Search Anything In Dataset")
        if search_value:
            filter_df = filter_df[filter_df.astype(str).apply(
                lambda row: row.str.contains(search_value, case=False).any(), axis=1
            )]

        #col filter

        st.subheader("Column Filter")

        col_name,col_value = st.columns(2)
        with col_name:
            col_name=st.selectbox("Select Column",filter_df.columns)

        with col_value:
            col_value=st.selectbox("Select Value",filter_df[col_name].dropna().unique())

        if st.button("Search Data"):
            filter_df=filter_df[filter_df[col_name]==col_value]

        #disply row

        st.subheader("Row Display")

        row = st.slider(
            "Number of Rows to Display",
            min_value=10,
            max_value=len(filter_df),
            value=min(100, len(filter_df))
        )

    st.divider()

    #disply dataset

    st.subheader("Dataset")
    st.dataframe(filter_df.head(row), use_container_width=True,hide_index=True)
    st.divider()

    #display full dataset

    if st.checkbox("Show Full Dataset"):
        st.subheader("Full Dataset")
        st.dataframe(df, use_container_width=True,hide_index=True)

    st.divider()

    st.subheader("Statistics")
    numeric_cols = df.select_dtypes(include=["int64", "float64"]).columns

    if len(numeric_cols) > 0:
        selected_cols = st.selectbox("Select Numeric Columns", numeric_cols)
        st.write(filter_df[selected_cols].describe())
    st.divider()

    st.subheader("Download dataset")
    csv = filter_df.to_csv(index=False).encode("utf-8")
    st.download_button("Download Dataset",csv, "Filter-dataset.csv", "text/csv")


if selected == "Overview":
    st.title("Spotify Music Analytics Overview 🎧")

    st.divider()

    st.caption("High-level summary of the Spotify dataset including key metrics and categorical distributions.")

    df["duration_min"] = df["duration"] / 60
    total_duration_hours = df["duration_min"].sum() / 60

    songs, artist, genre, avg_popularity, avg_stream, total_duration = st.columns(6)

    songs.metric("Total Songs", len(df["song_title"]))
    artist.metric("Total Artists", df["artist"].nunique())
    genre.metric("Total Genres", df["genre"].nunique())
    avg_popularity.metric("Average Popularity", f"{df['popularity'].mean():.2f} / 100")
    avg_stream.metric("Average Streams", f"{df['stream'].mean():,.0f}")
    total_duration.metric("Total Catalog Hours", f"{total_duration_hours:,.0f}")

    st.divider()

    st.subheader("Catalog Performance by Genre")

    genre_metrics = df.groupby("genre").agg(
        total_songs=("song_title", "count"),
        total_artists=("artist", "nunique"),
        total_duration_min=("duration_min", "sum"),
        avg_popularity=("popularity", "mean"),
        avg_stream=("stream", "mean")
    ).sort_values("avg_popularity", ascending=False)

    st.dataframe(
        genre_metrics.style.format({
            "total_songs": "{:,}",
            "total_artists": "{:,}",
            "total_duration_min": "{:,.0f}",
            "avg_popularity": "{:.2f}",
            "avg_stream": "{:,.0f}"
        }).background_gradient(
            subset=["avg_popularity", "avg_stream"], cmap="turbo_r"
        ),
        use_container_width=True
    )

    st.divider()

    st.subheader("Music Catalog Distribution")

    col1,col2 = st.columns(2)

    with col1:

        st.subheader("Language Distribution")

        lan_wise = df.groupby("language")["song_id"].count().reset_index(name="Total Songs")
        lan_wise["Share %"] = (lan_wise["Total Songs"] / lan_wise["Total Songs"].sum() * 100).round(2)

        lan_wise = lan_wise.sort_values("Total Songs", ascending=False)

        st.dataframe(lan_wise, use_container_width=True, hide_index=True)

    with col2:

        st.subheader("Genre Distribution")

        genre_dist = df.groupby("genre")["song_id"].count().reset_index(name="Total Songs")
        genre_dist["Share %"] = (genre_dist["Total Songs"] / genre_dist["Total Songs"].sum() * 100).round(2)

        genre_dist = genre_dist.sort_values("Total Songs", ascending=False)

        st.dataframe(genre_dist, use_container_width=True, hide_index=True)


    st.divider()

    st.subheader("Content Characteristics")

    col3,col4 = st.columns(2)

    with col3:
        st.subheader("Explicit Content Distribution")

        explicit_dist = df.groupby("explicit_content")["song_id"].count().reset_index(name="Total Songs")
        explicit_dist["Share %"] = (explicit_dist["Total Songs"] / explicit_dist["Total Songs"].sum() * 100).round(2)

        st.dataframe(explicit_dist, use_container_width=True, hide_index=True)

    with col4:
        st.subheader("Collaboration Presence")

        df["collaboration_type"] = df["collaboration"].apply(
            lambda x: "Collaborative Song" if pd.notna(x) and str(x).strip() != "" else "Solo Song"
        )

        collab_dist = df.groupby("collaboration_type")["song_id"].count().reset_index(name="Total Songs")
        collab_dist["Share %"] = (collab_dist["Total Songs"] / collab_dist["Total Songs"].sum() * 100).round(2)

        st.dataframe(collab_dist, use_container_width=True, hide_index=True)

    st.divider()

    # section 3

    st.subheader("Creative Contribution Analysis")
    st.caption("Top 20 contributors by streams")

    col5, col6 = st.columns(2)

    with col5:
        st.subheader("Top Artists")

        top_artists = df.groupby("artist").agg(
            Total_Songs=("song_id", "count"),
            Total_Streams=("stream", "sum"),
            Avg_Popularity=("popularity", "mean")
        ).sort_values("Total_Streams", ascending=False).head(20)

        st.dataframe(
            top_artists.style.format({
                "Total_Streams": "{:,.0f}",
                "Avg_Popularity": "{:.2f}"
            }),
            use_container_width=True
        )

    with col6:
        st.subheader("Top Albums")

        top_albums = df.groupby("album").agg(
            Total_Songs=("song_id", "count"),
            Total_Streams=("stream", "sum"),
            Avg_Popularity=("popularity", "mean")
        ).sort_values("Total_Streams", ascending=False).head(20)

        st.dataframe(
            top_albums.style.format({
                "Total_Streams": "{:,.0f}",
                "Avg_Popularity": "{:.2f}"
            }),
            use_container_width=True
        )

    st.divider()

    st.subheader("Music Industry Participation")

    col7, col8 = st.columns(2)

    with col7:
        st.subheader("Top Producers")

        top_producers = df.groupby("producer").agg(
            Total_Songs=("song_id", "count"),
            Total_Streams=("stream", "sum")
        ).sort_values("Total_Streams", ascending=False).head(20)

        st.dataframe(
            top_producers.style.format({
                "Total_Songs": "{:,.0f}",
                "Total_Streams": "{:,.0f}"
            }),
            use_container_width=True
        )

    with col8:
        st.subheader("Top Record Labels")

        top_labels = df.groupby("label").agg(
            Total_Songs=("song_id", "count"),
            Total_Streams=("stream", "sum")
        ).sort_values("Total_Streams", ascending=False).head(20)

        st.dataframe(
            top_labels.style.format({
                "Total_Songs": "{:,.0f}",
                "Total_Streams": "{:,.0f}"
            }),
            use_container_width=True
        )

    st.divider()

    with st.expander("Dataset Quality & Integrity Check"):
        col1, col2 = st.columns(2)

        col1.metric("Duplicate Records", df.duplicated().sum())
        col2.metric("Unique Artists", df["artist"].nunique())

        missing_values = df.isna().sum()
        missing_values = missing_values[missing_values > 0].sort_values(ascending=False)
        st.subheader("Columns with Missing Values")
        if len(missing_values) > 0:
            st.dataframe(missing_values.rename("Missing Values"))
        st.info("Missing metadata fields may occur where album, producer, or collaboration information is unavailable.")

if selected=="Advanced Analysis":
    st.title("Spotify Advanced Music Analytics")
    st.divider()

    sun = (
        df.groupby(["genre", "artist"])
        .size()
        .reset_index(name="song_count")
        .sort_values(["genre", "song_count"], ascending=[True, False])
    )

    sun = sun.groupby("genre").head(10)

    fig1 = px.sunburst(
        sun,
        path=["genre", "artist"],
        values="song_count",
        color="genre",
        color_discrete_sequence=px.colors.qualitative.Dark24
    )

    fig1.update_layout(height=700,title="Top 10 Artists Across Music Genres")

    st.plotly_chart(fig1, use_container_width=True)
    st.divider()

    tree = (
        df.groupby(["label", "artist"])
        .size()
        .reset_index(name="song_count")
        .sort_values(["label", "song_count"], ascending=[True, False])
    )

    tree = tree.groupby("label").head(10)

    fig2 = px.treemap(
        tree,
        path=["label", "artist"],
        values="song_count",
        color="label",
        color_continuous_scale="Viridis"
    )

    fig2.update_layout(
        height=650,
        title="Top 10 Artists by Record Label"
    )

    st.plotly_chart(fig2, use_container_width=True)
    st.divider()

    fig3 = px.box(df, x="genre", y="popularity", color="genre")
    fig3.update_layout(showlegend=False, height=600,title="Popularity Score Variation Across Genres")
    st.plotly_chart(fig3, use_container_width=True)
    st.divider()

    # Sankey Diagram

    st.caption("Understanding how music genres distribute across global languages.")


    flow = df.groupby(["genre", "language"]).size().reset_index(name="count")

    source_label = flow["genre"].unique().tolist()
    target_label = flow["language"].unique().tolist()

    labels = source_label + target_label

    source = flow["genre"].apply(lambda x: labels.index(x)).tolist()
    target = flow["language"].apply(lambda x: labels.index(x)).tolist()


    value = flow["count"].tolist()


    fig4 = go.Figure(data=[go.Sankey(
        node=dict(
            pad=20,
            thickness=25,
            line=dict(color="black", width=0.5),
            label=labels
        ),
        link=dict(
            source=source,
            target=target,
            value=value
        )
    )])

    fig4.update_layout(
        height=700,
        title="Global Music Landscape: Genre → Language Distribution"
    )

    st.plotly_chart(fig4, use_container_width=True)
    st.divider()

if selected == "Dashboard":
    st.title("Spotify Visual Overview")
    st.divider()

    st.subheader("Core Data Distributions")
    f1,f2=st.columns(2)
    with f1:
            fig1 = px.histogram(df, x="popularity", nbins=30, title="Popularity Distribution")
            fig1.update_traces(marker_line_width=1.5, marker_line_color="white")
            st.plotly_chart(fig1, use_container_width=True)

    with f2:
        fig2 = px.histogram(df, x="duration", nbins=30, title="Duration Distribution")
        fig2.update_traces(marker_line_width=1.5, marker_line_color="white")
        st.plotly_chart(fig2, use_container_width=True)

    st.write("")

    fig3 = px.histogram(df, x="stream", nbins=50, title="Stream Distribution (Log Scale)", log_y=True)
    fig3.update_traces(marker_line_width=1.5, marker_line_color="white")
    st.plotly_chart(fig3, use_container_width=True)

    st.divider()

    st.subheader("Categorical Breakdown")
    f3,f4=st.columns(2)

    with f3:
        count = df.groupby("genre")["song_id"].count().reset_index().sort_values("song_id", ascending=False)
        fig4 = px.bar(count, x="genre", y="song_id",
                      labels={"genre": "Genre", "song_id": "Number Of Songs"},
                      title="Number of Songs by Genre",
                      color="genre")
        fig4.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig4, use_container_width=True)

    with f4:
        num = df.groupby("label")["song_id"].count().reset_index().sort_values("song_id", ascending=False).head(15)
        fig5 = px.bar(num, x="label", y="song_id",
                      labels={"label": "Label", "song_id": "Number Of Songs"},
                      title="Top 15 Labels by Song Count",
                      color="label")
        fig5.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig5, use_container_width=True)

    st.divider()

    st.subheader("Content Attributes")
    explicit = df.groupby("explicit_content")["song_id"].count().reset_index()
    fig6 = px.pie(explicit, values="song_id", names="explicit_content", hole=0.4,
                  color="explicit_content", title="Explicit Content Proportion")
    st.plotly_chart(fig6, use_container_width=True)


    st.divider()

    st.subheader("Feature Relationships & Correlations")
    f6,f7 = st.columns(2)
    with f6:
        # Added opacity=0.5 because 50k points will overlap heavily
        fig7 = px.scatter(df, x="popularity", y="stream",
                          title="Popularity Vs Stream",
                          labels={"popularity": "Popularity", "stream": "Stream"},
                          color="popularity", opacity=0.5)
        st.plotly_chart(fig7, use_container_width=True)

    with f7:
        fig8 = px.violin(df, x="explicit_content", y="duration", color="explicit_content", box=True)
        fig8.update_layout(showlegend=False, title="Duration Distribution by Explicit Content")
        st.plotly_chart(fig8, use_container_width=True)

    st.write("")

    fig9 = px.scatter(df, x="duration", y="popularity", size="stream", color="genre",
                      title="Duration vs Popularity (Bubble size = Streams)",
                      opacity=0.6, size_max=40)
    st.plotly_chart(fig9, use_container_width=True)

    st.divider()

    if "release_date" in df.columns:
        df['release_year'] = pd.to_datetime(df['release_date'], errors='coerce').dt.year

    st.subheader("Historical Trends")
    f8, f9 = st.columns(2)
    with f8:
        releases_per_year = df.groupby('release_year')["song_id"].count().reset_index()

        fig10 = px.line(releases_per_year, x="release_year", y="song_id",
                        title="Total Track Releases Per Year",
                        labels={"release_year": "Year", "song_id": "Number of Releases"},
                        markers=True)
        st.plotly_chart(fig10, use_container_width=True)

    with f9:
        top_4_genres = df['genre'].value_counts().head(4).index.tolist()
        df_top_genres = df[df['genre'].isin(top_4_genres)]
        genre_trends = df_top_genres.groupby(['release_year', 'genre'])["song_id"].count().reset_index()

        fig11 = px.area(genre_trends, x="release_year", y="song_id", color="genre",
                        title="Dominance of Top 4 Genres Over Time",
                        labels={"release_year": "Year", "song_id": "Number of Releases", "genre": "Genre"})

        st.plotly_chart(fig11, use_container_width=True)

    st.divider()

def Show_graph():
    return st.button("Show Graph")

if selected == "Data Assistant":
    st.title("🤖 Data Assistant")
    st.divider()
    st.info(
        "💡 **Hint:** Try asking things like: *'Show me genre analysis', 'What is the average popularity?', or 'Tell me about streams.'*")
    user_question = st.text_input(
        "🔍 What would you like to know?",
        placeholder="Type your question here..."
    )

    if user_question:
        q = user_question.lower()


        if "stream" in q:
            total_streams = df["stream"].sum()
            st.success(f"Total Streams in dataset: {total_streams:,}")
            if Show_graph():
                fig = px.histogram(df, x="stream", nbins=50, title="Stream Distribution (Log Scale)", log_y=True)
                st.plotly_chart(fig, use_container_width=True)


        elif "popular" in q:
            avg_pop = df["popularity"].mean()
            st.success(f"Average Popularity: {avg_pop:.2f}")
            if Show_graph():
                fig = px.histogram(df, x="popularity", nbins=30, title="Popularity Distribution")
                st.plotly_chart(fig, use_container_width=True)

        elif "genre" in q:
            genre_counts = df["genre"].value_counts()
            st.success(f"Most Common Genre: {genre_counts.idxmax()}")

            if Show_graph():
                fig = px.bar(x=genre_counts.index, y=genre_counts.values,
                             title="Number of Songs by Genre",
                             labels={"x": "Genre", "y": "Number of Songs"},
                             color=genre_counts.index)
                st.plotly_chart(fig, use_container_width=True)


        elif "duration" in q:
            avg_dur = df["duration"].mean()
            st.success(f"Average Duration: {avg_dur:.2f} seconds")

            if Show_graph():
                fig = px.histogram(df, x="duration", nbins=30, title="Duration Distribution")
                fig.update_traces(marker_line_width=1.5, marker_line_color="white")
                st.plotly_chart(fig, use_container_width=True)

        elif "explicit" in q:
            explicit_counts = df["explicit_content"].value_counts()
            st.success(f"Total Explicit Songs: {explicit_counts.get('Yes', 0)}")

            if Show_graph():
                fig = px.pie(names=explicit_counts.index, values=explicit_counts.values,
                             title="Explicit Content Distribution", hole=0.4)
                st.plotly_chart(fig, use_container_width=True)

        elif "artist" in q:
            artist_counts = df["artist"].value_counts()
            st.success(f"Artist with most songs: {artist_counts.idxmax()}")

            if Show_graph():
                top_artists = artist_counts.head(10)
                fig = px.bar(x=top_artists.index, y=top_artists.values,
                             title="Top 10 Artists by Song Count",
                             labels={"x": "Artist", "y": "Number of Songs"})
                st.plotly_chart(fig, use_container_width=True)

                # Language Analysis
        elif "language" in q:
                lang_counts = df["language"].value_counts()
                st.success(f"Most Common Language: {lang_counts.idxmax()}")

                if Show_graph():
                    top_langs = lang_counts.head(10)
                    fig = px.pie(names=top_langs.index, values=top_langs.values,
                                 title="Top 10 Languages Distribution")
                    st.plotly_chart(fig, use_container_width=True)

        elif "label" in q or "record" in q:
                label_counts = df["label"].value_counts()
                st.success(f"Top Record Label: {label_counts.idxmax()}")

                if Show_graph():
                    top_labels = label_counts.head(10)
                    fig = px.bar(x=top_labels.index, y=top_labels.values,
                                 title="Top 10 Record Labels by Song Count",
                                 labels={"x": "Record Label", "y": "Number of Songs"},
                                 color=top_labels.index)
                    fig.update_layout(xaxis_tickangle=-45)
                    st.plotly_chart(fig, use_container_width=True)

        elif "year" in q or "release" in q:
                if 'release_year' not in df.columns:
                    df['release_year'] = pd.to_datetime(df['release_date'], errors='coerce').dt.year

                year_counts = df["release_year"].value_counts().sort_index()
                st.success(f"Year with most releases: {int(year_counts.idxmax())}")

                if Show_graph():
                    fig = px.line(x=year_counts.index, y=year_counts.values,
                                  title="Song Releases Over Time",
                                  labels={"x": "Year", "y": "Number of Releases"},
                                  markers=True)
                    st.plotly_chart(fig, use_container_width=True)

        elif "collaboration" in q or "collab" in q:
                collab_count = df["collaboration"].notna().sum()
                st.success(f"Total Collaborations found: {collab_count:,}")

                if Show_graph():
                    df['has_collab'] = df['collaboration'].notna().map({True: 'Collaboration', False: 'Solo'})
                    collab_dist = df['has_collab'].value_counts()

                    fig = px.pie(names=collab_dist.index, values=collab_dist.values,
                                 title="Solo vs Collaborative Tracks", hole=0.4)
                    st.plotly_chart(fig, use_container_width=True)

        elif "producer" in q:
                prod_counts = df["producer"].value_counts()
                st.success(f"Most prolific Producer: {prod_counts.idxmax()}")

                if Show_graph():
                    top_prods = prod_counts.head(10)
                    fig = px.bar(x=top_prods.index, y=top_prods.values,
                                 title="Top 10 Producers",
                                 labels={"x": "Producer", "y": "Number of Songs"})
                    fig.update_layout(xaxis_tickangle=-45)
                    st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning(
                "Please enter a valid question ..! Try asking about streams, popularity, genre, duration, explicit content, artists, languages, labels, year, collaborations, or producers.")
            st.divider()
