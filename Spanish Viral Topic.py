# Input Fields
days = st.number_input("Enter Days to Search (1-30):", min_value=1, max_value=30, value=5)

# List of broader keywords
keywords = [
"Salud masculina después de los 50", "Hombres mayores de 50", "Hombres mayores de 60", "Salud íntima masculina",
"Problemas de próstata", "Salud de la próstata", "Inflamación de la próstata", "Próstata agrandada",
"Hiperplasia prostática benigna", "Cáncer de próstata", "Dolor de próstata", "Próstata inflamada síntomas",
"Orinar por la noche", "Micción nocturna", "Orinar frecuentemente", "Problemas al orinar",
"Vaciar la vejiga", "Incontinencia urinaria", "Ganas constantes de orinar", "Nocturia",
"Disfunción eréctil", "Problemas de erección", "Erecciones débiles", "Erecciones firmes",
"Erección dura", "Falta de erección", "Pérdida de erección", "Flujo sanguíneo al pene",
"Potencia masculina", "Vigor sexual", "Salud sexual masculina", "Libido baja",
"Masturbación en hombres mayores", "Masturbación después de los 50", "Masturbación y próstata",
"Eyaculación frecuente", "Dolor al eyacular", "Eyaculación precoz", "Eyaculación retardada",
"Testosterona baja", "Disminución de testosterona", "Aumentar la testosterona naturalmente",
"Desequilibrio hormonal masculino", "Energía masculina baja",
"Remedios naturales para hombres", "Remedios caseros masculinos", "Alimentos para la próstata",
"Frutas para la salud masculina", "Semillas para la próstata", "Vitaminas para hombres mayores",
"Minerales para la salud sexual", "Aceites naturales", "Bebidas naturales",
"Ejercicios para la próstata", "Ejercicios de Kegel para hombres", "Suelo pélvico masculino",
"Masaje prostático", "Masaje para mejorar la erección", "Estiramientos para la circulación",
"Rutina masculina diaria",
"Problemas de sueño en hombres", "Levantarse a orinar por la noche", "Control urinario nocturno",
"Errores que dañan la próstata", "Hábitos que destruyen la salud masculina",
"Señales de alarma en hombres", "Daño silencioso de la próstata",
"Consejo del urólogo", "Recomendación médica", "Opinión médica",
"Verdad médica", "Lo que los médicos no dicen"
]

# Fetch Data Button
if st.button("Fetch Data"):
    try:
        # Calculate date range
        start_date = (datetime.utcnow() - timedelta(days=int(days))).isoformat("T") + "Z"
        all_results = []

        # Iterate over the list of keywords
        for keyword in keywords:
            st.write(f"Searching for keyword: {keyword}")

            # Define search parameters
            search_params = {
                "part": "snippet",
                "q": keyword,
                "type": "video",
                "order": "viewCount",
                "publishedAfter": start_date,
                "maxResults": 5,
                "key": API_KEY,
            }

            # Fetch video data
            response = requests.get(YOUTUBE_SEARCH_URL, params=search_params)
            data = response.json()

            # Check if "items" key exists
            if "items" not in data or not data["items"]:
                st.warning(f"No videos found for keyword: {keyword}")
                continue

            videos = data["items"]
            video_ids = [video["id"]["videoId"] for video in videos if "id" in video and "videoId" in video["id"]]
            channel_ids = [video["snippet"]["channelId"] for video in videos if "snippet" in video and "channelId" in video["snippet"]]

            if not video_ids or not channel_ids:
                st.warning(f"Skipping keyword: {keyword} due to missing video/channel data.")
                continue

            # Fetch video statistics
            stats_params = {"part": "statistics", "id": ",".join(video_ids), "key": API_KEY}
            stats_response = requests.get(YOUTUBE_VIDEO_URL, params=stats_params)
            stats_data = stats_response.json()

            if "items" not in stats_data or not stats_data["items"]:
                st.warning(f"Failed to fetch video statistics for keyword: {keyword}")
                continue

            # Fetch channel statistics
            channel_params = {"part": "statistics", "id": ",".join(channel_ids), "key": API_KEY}
            channel_response = requests.get(YOUTUBE_CHANNEL_URL, params=channel_params)
            channel_data = channel_response.json()

            if "items" not in channel_data or not channel_data["items"]:
                st.warning(f"Failed to fetch channel statistics for keyword: {keyword}")
                continue

            stats = stats_data["items"]
            channels = channel_data["items"]

            # Collect results
            for video, stat, channel in zip(videos, stats, channels):
                title = video["snippet"].get("title", "N/A")
                description = video["snippet"].get("description", "")[:200]
                video_url = f"https://www.youtube.com/watch?v={video['id']['videoId']}"
                views = int(stat["statistics"].get("viewCount", 0))
                subs = int(channel["statistics"].get("subscriberCount", 0))

                if subs < 10000:  # Only include channels with fewer than 10,000 subscribers
                    all_results.append({
                        "Title": title,
                        "Description": description,
                        "URL": video_url,
                        "Views": views,
                        "Subscribers": subs
                    })

        # Display results
        if all_results:
            st.success(f"Found {len(all_results)} results across all keywords!")
            for result in all_results:
                st.markdown(
                    f"**Title:** {result['Title']}  \n"
                    f"**Description:** {result['Description']}  \n"
                    f"**URL:** [Watch Video]({result['URL']})  \n"
                    f"**Views:** {result['Views']}  \n"
                    f"**Subscribers:** {result['Subscribers']}"
                )
                st.write("---")
        else:
            st.warning("No results found for channels with fewer than 3,000 subscribers.")

    except Exception as e:
        st.error(f"An error occurred: {e}")
